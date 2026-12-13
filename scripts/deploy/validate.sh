#!/bin/bash
set -euo pipefail
for attempt in $(seq 1 15); do
  if curl --fail --silent http://127.0.0.1:3000/health; then exit 0; fi
  sleep 3
done
journalctl -u deployshield --no-pager -n 30
exit 1
