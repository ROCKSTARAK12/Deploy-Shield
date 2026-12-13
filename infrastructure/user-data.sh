#!/bin/bash
set -euxo pipefail

exec > >(tee /var/log/deployshield-bootstrap.log) 2>&1

dnf install -y nodejs22 nodejs22-npm ruby wget

alternatives --set node /usr/bin/node-22 || true
alternatives --set npm /usr/bin/npm-22 || true

node --version
npm --version

cd /tmp
wget -O codedeploy-install https://aws-codedeploy-ap-south-1.s3.ap-south-1.amazonaws.com/latest/install

chmod +x codedeploy-install
./codedeploy-install auto

systemctl enable --now codedeploy-agent
systemctl enable --now amazon-ssm-agent

mkdir -p /opt/deployshield

cat > /opt/deployshield/bootstrap.js <<'EOF'
const http = require('http');

http.createServer((req, res) => {
    res.writeHead(200, {'Content-Type': 'application/json'});
    res.end(JSON.stringify({
        application: 'DeployShield',
        status: 'healthy',
        release: 'bootstrap'
    }));
}).listen(3000, '0.0.0.0');
EOF

NODE_PATH=$(command -v node)

cat > /etc/systemd/system/deployshield.service <<EOF
[Unit]
Description=DeployShield Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/opt/deployshield
ExecStart=$NODE_PATH /opt/deployshield/bootstrap.js
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

chown -R ec2-user:ec2-user /opt/deployshield

systemctl daemon-reload
systemctl enable --now deployshield

curl --fail --retry 10 --retry-connrefused --retry-delay 3 http://localhost:3000/health
