---
name: secrets-check
description: Scan the repo for leaked keys, tokens, certificates and account details before committing, pushing or making the repo public. Use before any push, before the submission, or when someone pasted credentials.
---

# Secrets check

1. Run `make secrets` (gitleaks over the working tree and the full git history).
2. Also check by hand: `devices/iot/certs/` must not be tracked (`git ls-files devices/iot/certs` returns nothing); no `.env*` files tracked; no AWS account ids or ARNs with account ids in docs.
3. If anything is found: remove it, then treat the secret as leaked. Tell the human to rotate it now. If it reached git history, the repo must stay private until history is rewritten; ask a human before rewriting.
4. Report "clean" only when the scan and the manual checks pass.
