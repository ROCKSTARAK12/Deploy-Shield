#!/bin/bash
set -euo pipefail
cd /opt/deployshield
npm ci --omit=dev --no-audit --no-fund
id deployshield >/dev/null 2>&1 || useradd --system --home /opt/deployshield --shell /sbin/nologin deployshield
chown -R deployshield:deployshield /opt/deployshield
cat >/etc/systemd/system/deployshield.service <<'UNIT'
[Unit]
Description=DeployShield application
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=deployshield
WorkingDirectory=/opt/deployshield
EnvironmentFile=/etc/deployshield.env
ExecStart=/usr/bin/node app/server.js
Restart=always
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable deployshield
