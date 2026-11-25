#!/usr/bin/env bash
# Create an IoT Core thing, certificate and least-privilege policy for one device, in one go.
# Certificates land in devices/iot/certs/<device-id>/ (gitignored). Never commit them.
#
#   ./devices/iot/provision.sh board-1 [region]
set -euo pipefail

DEVICE_ID="${1:?usage: provision.sh <device-id> [region]}"
REGION="${2:-${AWS_REGION:-us-east-1}}"
PREFIX="${TOPIC_PREFIX:-hackkit}"
DIR="$(cd "$(dirname "$0")" && pwd)/certs/${DEVICE_ID}"
mkdir -p "$DIR"
chmod 700 "$DIR"

ACCOUNT="$(aws sts get-caller-identity --query Account --output text)"
ARN_BASE="arn:aws:iot:${REGION}:${ACCOUNT}"
POLICY="${PREFIX}-${DEVICE_ID}-policy"

aws iot create-thing --thing-name "$DEVICE_ID" --region "$REGION" >/dev/null 2>&1 || true

CERT_ARN="$(aws iot create-keys-and-certificate --set-as-active --region "$REGION" \
  --certificate-pem-outfile "$DIR/device.pem.crt" \
  --public-key-outfile "$DIR/public.pem.key" \
  --private-key-outfile "$DIR/private.pem.key" \
  --query certificateArn --output text)"
chmod 600 "$DIR"/*.key

cat > "$DIR/policy.json" <<JSON
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "iot:Connect", "Resource": "${ARN_BASE}:client/${DEVICE_ID}"},
    {"Effect": "Allow", "Action": "iot:Publish", "Resource": "${ARN_BASE}:topic/${PREFIX}/events/${DEVICE_ID}"},
    {"Effect": "Allow", "Action": "iot:Subscribe", "Resource": "${ARN_BASE}:topicfilter/${PREFIX}/commands/${DEVICE_ID}"},
    {"Effect": "Allow", "Action": "iot:Receive", "Resource": "${ARN_BASE}:topic/${PREFIX}/commands/${DEVICE_ID}"}
  ]
}
JSON

aws iot create-policy --policy-name "$POLICY" --policy-document "file://$DIR/policy.json" --region "$REGION" >/dev/null 2>&1 || true
aws iot attach-policy --policy-name "$POLICY" --target "$CERT_ARN" --region "$REGION"
aws iot attach-thing-principal --thing-name "$DEVICE_ID" --principal "$CERT_ARN" --region "$REGION"
curl -fsSL https://www.amazontrust.com/repository/AmazonRootCA1.pem -o "$DIR/AmazonRootCA1.pem"

ENDPOINT="$(aws iot describe-endpoint --endpoint-type iot:Data-ATS --region "$REGION" --query endpointAddress --output text)"
echo "Provisioned ${DEVICE_ID}. Run:"
echo "  python -m devices.adapters.mqtt_adapter --device ${DEVICE_ID} --endpoint ${ENDPOINT} --certs ${DIR}"
echo "Blocked port 8883? add --port 443"
