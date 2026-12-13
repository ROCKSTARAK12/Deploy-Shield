#!/bin/bash

set -euo pipefail

cd /opt/deployshield/app-release

echo "Installing production dependencies"

npm ci --omit=dev

chown -R ec2-user:ec2-user /opt/deployshield/app-release