#!/bin/bash

set -euo pipefail

NODE_PATH=$(command -v node)

cat > /etc/systemd/system/deployshield.service <<EOF
[Unit]
Description=DeployShield Production Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/opt/deployshield/app-release
ExecStart=$NODE_PATH /opt/deployshield/app-release/app/server.js
Environment=NODE_ENV=production
Environment=PORT=3000
Environment=AWS_REGION=ap-south-1
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable deployshield
systemctl restart deployshield

echo "Application started"