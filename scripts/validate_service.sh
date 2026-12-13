#!/bin/bash
set -euo pipefail

echo "Validating application health"

for i in $(seq 1 20); do
    if curl --fail --silent --show-error \
        --max-time 3 \
        http://127.0.0.1:3000/health; then
        echo ""
        echo "Health validation successful"
        exit 0
    fi

    echo "Health check failed (attempt ${i}/20). Retrying..."
    sleep 3
done

echo "Deployment validation failed"
exit 1
