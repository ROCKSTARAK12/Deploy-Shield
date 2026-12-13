#!/bin/bash
set -euo pipefail

NODE_PATH=$(command -v node)

# Remove legacy drop-in overrides to avoid stale environment variables
rm -rf /etc/systemd/system/deployshield.service.d

cat > /etc/systemd/system/deployshield.service <<EOF
[Unit]
Description=DeployShield Production Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/opt/deployshield/app-release
ExecStart=${NODE_PATH} /opt/deployshield/app-release/app/server.js
Environment=NODE_ENV=production
Environment=PORT=3000
EnvironmentFile=-/etc/deployshield.env
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable deployshield
systemctl restart deployshield

echo "Application started"
