#!/usr/bin/env bash
# Team access for game day: IAM users that sign in with a console password, plus one shared admin role.
# No access keys: teammates use `aws login` (browser sign-in, short-lived creds) and assume the role.
#
#   scripts/team_access.sh create <passwords-file> user1 user2 ...   # writes temp passwords to <passwords-file> (chmod 600)
#   scripts/team_access.sh delete user1 user2 ...                    # removes users, group and role after the event
#
# Safe on camera: prints no passwords and masks the account id.
set -euo pipefail

ROLE=HackathonTeamAdmin
GROUP=hackathon-team
TAG='Key=Purpose,Value=reinvent-hackathon'

acct=$(aws sts get-caller-identity --query Account --output text)
role_arn="arn:aws:iam::${acct}:role/${ROLE}"
mask() { sed "s/${acct}/****${acct: -4}/g"; }

create() {
  local pwfile=$1; shift
  (umask 077 && : >"$pwfile")

  if ! aws iam get-role --role-name "$ROLE" >/dev/null 2>&1; then
    aws iam create-role --role-name "$ROLE" --max-session-duration 43200 --tags "$TAG" \
      --description "Game-day admin role for the hackathon team. Delete after the event." \
      --assume-role-policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"AWS\":\"arn:aws:iam::${acct}:root\"},\"Action\":[\"sts:AssumeRole\",\"sts:SetSourceIdentity\"]}]}" >/dev/null
    aws iam attach-role-policy --role-name "$ROLE" --policy-arn arn:aws:iam::aws:policy/AdministratorAccess
    echo "created role $ROLE (AdministratorAccess, 12h sessions)"
  fi

  if ! aws iam get-group --group-name "$GROUP" >/dev/null 2>&1; then
    aws iam create-group --group-name "$GROUP" >/dev/null
    aws iam attach-group-policy --group-name "$GROUP" --policy-arn arn:aws:iam::aws:policy/SignInLocalDevelopmentAccess
    aws iam attach-group-policy --group-name "$GROUP" --policy-arn arn:aws:iam::aws:policy/IAMUserChangePassword
    aws iam attach-group-policy --group-name "$GROUP" --policy-arn arn:aws:iam::aws:policy/AdministratorAccess  # console works without Switch role
    aws iam put-group-policy --group-name "$GROUP" --policy-name assume-team-role-and-own-mfa --policy-document "{
      \"Version\":\"2012-10-17\",\"Statement\":[
        {\"Effect\":\"Allow\",\"Action\":[\"sts:AssumeRole\",\"sts:SetSourceIdentity\"],\"Resource\":\"${role_arn}\"},
        {\"Effect\":\"Allow\",\"Action\":[\"iam:CreateVirtualMFADevice\",\"iam:DeleteVirtualMFADevice\"],\"Resource\":\"arn:aws:iam::${acct}:mfa/\${aws:username}*\"},
        {\"Effect\":\"Allow\",\"Action\":[\"iam:EnableMFADevice\",\"iam:ResyncMFADevice\",\"iam:ListMFADevices\",\"iam:GetUser\"],\"Resource\":\"arn:aws:iam::${acct}:user/\${aws:username}\"},
        {\"Effect\":\"Allow\",\"Action\":[\"iam:ListVirtualMFADevices\"],\"Resource\":\"*\"}]}"
    echo "created group $GROUP (admin, aws login, change own password, own MFA)"
  fi

  for u in "$@"; do
    aws iam create-user --user-name "$u" --tags "$TAG" >/dev/null
    aws iam add-user-to-group --user-name "$u" --group-name "$GROUP"
    pw=$(python3 -c 'import secrets,string;a=string.ascii_letters+string.digits;print("Hk-"+"".join(secrets.choice(a) for _ in range(18))+"-9a")')
    aws iam create-login-profile --user-name "$u" --password "$pw" --password-reset-required >/dev/null
    printf '%s\t%s\n' "$u" "$pw" >>"$pwfile"
    echo "created user $u (temporary password, must change on first sign-in)"
  done
  echo "console sign-in: https://${acct}.signin.aws.amazon.com/console" | mask
  echo "team role: ${role_arn}" | mask
}

delete() {
  for u in "$@"; do
    aws iam get-user --user-name "$u" >/dev/null 2>&1 || continue
    aws iam delete-login-profile --user-name "$u" 2>/dev/null || true
    for d in $(aws iam list-mfa-devices --user-name "$u" --query 'MFADevices[].SerialNumber' --output text); do
      aws iam deactivate-mfa-device --user-name "$u" --serial-number "$d"
      aws iam delete-virtual-mfa-device --serial-number "$d" 2>/dev/null || true
    done
    for k in $(aws iam list-access-keys --user-name "$u" --query 'AccessKeyMetadata[].AccessKeyId' --output text); do
      aws iam delete-access-key --user-name "$u" --access-key-id "$k"
    done
    aws iam remove-user-from-group --user-name "$u" --group-name "$GROUP" 2>/dev/null || true
    aws iam delete-user --user-name "$u"
    echo "deleted user $u"
  done
  if aws iam get-group --group-name "$GROUP" >/dev/null 2>&1 \
    && [[ -z "$(aws iam get-group --group-name "$GROUP" --query 'Users[].UserName' --output text)" ]]; then
    aws iam delete-group-policy --group-name "$GROUP" --policy-name assume-team-role-and-own-mfa 2>/dev/null || true
    for p in SignInLocalDevelopmentAccess IAMUserChangePassword AdministratorAccess; do
      aws iam detach-group-policy --group-name "$GROUP" --policy-arn "arn:aws:iam::aws:policy/$p" 2>/dev/null || true
    done
    aws iam delete-group --group-name "$GROUP" && echo "deleted group $GROUP"
    aws iam detach-role-policy --role-name "$ROLE" --policy-arn arn:aws:iam::aws:policy/AdministratorAccess 2>/dev/null || true
    aws iam delete-role --role-name "$ROLE" 2>/dev/null && echo "deleted role $ROLE"
  fi
}

cmd=${1:?usage: team_access.sh create <passwords-file> users... | delete users...}
shift
"$cmd" "$@"
