#!/bin/bash
set -euo pipefail
# Explicit fault injection ONLY for the dedicated teacher-demo artifact.
if node -e "process.exit(require('/opt/deployshield/release.json').failAfterTraffic ? 0 : 1)"; then
  echo 'Controlled post-traffic validation failure: CodeDeploy must restore the previous fleet.'
  exit 1
fi
bash /opt/deployshield/scripts/deploy/validate.sh
