"""Builds the standalone 5-8 page Last-Minute Revision PDF HTML source."""
from diagrams import svg_architecture, svg_alb_weights, svg_rollback_paths
from helpers import code_block, viva_box, warn_box, tip_box

def build_revision_html() -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DeployShield — Last-Minute Revision Cheat Sheet</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<div class="cover" style="min-height: 245mm;">
  <div>
    <span class="cover-badge">Morning Revision · 20-Minute Emergency Guide</span>
    <h1>DeployShield: Last-Minute Viva Revision</h1>
    <p class="subtitle">One-Page Architecture, CI/CD, Top 40 Viva Q&amp;As, Honest Gaps, Memory Tricks &amp; Speeches</p>
    {svg_architecture()}
  </div>
  <div class="cover-footer">
    <strong>Project:</strong> DeployShield / ShopShield (UC03 · IT317E · CO3 · KIET) · <strong>Live URL:</strong> http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com
  </div>
</div>

<div class="chapter">
  <div class="chapter-tag">Page 2 · Core Mechanics</div>
  <h1 class="ch-title">CI/CD, ALB Switching &amp; Rollback at a Glance</h1>
  {svg_alb_weights()}
  {svg_rollback_paths()}
  <table>
    <thead><tr><th>AWS / DevOps Component</th><th>Role in DeployShield</th><th>Key Config / Fact</th></tr></thead>
    <tbody>
      <tr><td><strong>VPC &amp; Subnets</strong></td><td>Isolated Multi-AZ network</td><td><code>10.0.0.0/16</code>; 2 public (ALB/NAT) + 2 private (4 EC2s) across <code>1a/1b</code></td></tr>
      <tr><td><strong>EC2 &amp; ASGs</strong></td><td>Compute fleets (Blue &amp; Green)</td><td>4&times;<code>t3.micro</code>, IMDSv2 required, 8GB encrypted EBS, <code>desired=2</code></td></tr>
      <tr><td><strong>ALB &amp; Target Groups</strong></td><td>HTTP:80 entry + weighted forwarding</td><td><code>deployshield-tg</code> vs <code>deployshield-green-tg</code> (port <code>3000</code>, <code>ignore_changes</code>)</td></tr>
      <tr><td><strong>GitHub Actions + OIDC</strong></td><td>Keyless CI/CD orchestration</td><td>11 Jest tests, <code>npm audit</code>, immutable OIDC <code>sub</code> &rarr; STS temp creds</td></tr>
      <tr><td><strong>Amazon S3 + AWS SSM</strong></td><td>Artifacts &amp; zero-SSH deployment</td><td>Private AES-256 versioned bucket + <code>AWS-RunShellScript</code> on tagged EC2s</td></tr>
      <tr><td><strong>CloudWatch + Grafana k6</strong></td><td>Observability &amp; synthetic load</td><td><code>DeployShield-Production</code> + 2 alarms; k6: <code>17,970</code> reqs, <code>0%</code> fail, <code>40.94 ms</code> p95</td></tr>
    </tbody>
  </table>
</div>

<div class="chapter">
  <div class="chapter-tag">Page 3 · Speeches, Memory Tricks &amp; Honest Gaps</div>
  <h1 class="ch-title">Speeches, Memory Tricks &amp; Rubric Reality Check</h1>
  {viva_box("30-Second Opening Speech",
    "Good morning Professor. My project is DeployShield, a Blue-Green CI/CD pipeline on AWS for an e-commerce web application called ShopShield. Instead of updating live production servers directly and risking downtime, we maintain two isolated Multi-AZ Auto Scaling fleets—Blue and Green—behind an Application Load Balancer. Every code push runs automated tests and security audits in GitHub Actions, authenticates keylessly via OIDC, uploads an immutable archive to S3, deploys to the standby fleet via AWS SSM, validates /health and /version, and atomically switches ALB weights with automatic rollback on failure."
  )}
  {viva_box("20-Second Closing Speech",
    "In summary, DeployShield is verified with 11 passing application tests, zero high-severity production vulnerabilities, zero failed requests across 17,970 requests during a live 25-VU Blue-Green cutover, pre-switch 503 rejection, automatic post-switch rollback, and CloudWatch monitoring—with full cleanup documented via Terraform destroy after this demonstration."
  )}
  {tip_box("8 Unbreakable Memory Tricks",
    "<ul>"
    "<li><strong>ALB routes traffic; ASG manages EC2 count.</strong></li>"
    "<li><strong>S3 stores the release; SSM installs the release.</strong></li>"
    "<li><strong>GitHub Actions orchestrates; OIDC authenticates without keys.</strong></li>"
    "<li><strong>Health checks decide readiness; listener weights decide routing.</strong></li>"
    "<li><strong>Load testing measures availability; it does NOT trigger switching.</strong></li>"
    "<li><strong>Terraform creates infra; deploy.sh updates app versions.</strong></li>"
    "<li><strong>Blue &amp; Green are slots; release.json controls v2 SAVE10 features.</strong></li>"
    "<li><strong>Pre-switch 503 = Rejection; Post-switch fail = Rollback.</strong></li>"
    "</ul>"
  )}
  {warn_box("Be 100% Honest About These 5 Gaps (Never Bluff!)",
    "<ul>"
    "<li><strong>CodeDeploy Replaced:</strong> AWS Free plan gave <code>SubscriptionRequiredException</code>; replaced with GitHub Actions + SSM (<code>buildspec.yml</code>/<code>appspec.yml</code> retained inactive).</li>"
    "<li><strong>No Manual Approval Gate:</strong> Pushes to <code>main</code> auto-deploy (can be added via GitHub Environments).</li>"
    "<li><strong>No SNS on Alarms:</strong> CloudWatch alarms exist and show <code>OK</code>, without email/SMS SNS attached.</li>"
    "<li><strong>Static ASG Capacity &amp; Boot Fallback:</strong> No CPU scaling policy; ASG replacement boots <code>bootstrap.js</code>.</li>"
    "<li><strong>HTTP-Only &amp; Local TF State:</strong> Demo uses HTTP :80 (COOP browser notice) and gitignored local <code>terraform.tfstate</code>.</li>"
    "</ul>"
  )}
</div>

<div class="chapter">
  <div class="chapter-tag">Pages 4–6 · Top 40 Must-Know Quick Answers</div>
  <h1 class="ch-title">Top 40 Rapid-Fire Viva Answers</h1>
  <table>
    <thead><tr><th style="width:6%">#</th><th style="width:38%">Question</th><th style="width:56%">Crisp English Viva Answer</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>What problem does DeployShield solve?</td><td>Eliminates e-commerce release downtime via isolated Blue-Green deployments and instant ALB rollback.</td></tr>
      <tr><td>2</td><td>ShopShield vs DeployShield?</td><td>ShopShield (/) is the e-commerce store; DeployShield (/monitor.html &amp; pipeline) is the DevOps telemetry and automation platform.</td></tr>
      <tr><td>3</td><td>Why 4 EC2 instances &amp; 2 ASGs?</td><td>Two isolated fleets (Blue &amp; Green), each spanning 2 AZs (ap-south-1a, 1b) for Multi-AZ HA.</td></tr>
      <tr><td>4</td><td>Why private subnets for EC2?</td><td>No public IPs or SSH access; inbound port 3000 comes strictly from the ALB security group.</td></tr>
      <tr><td>5</td><td>Why NAT Gateway if customers don't use it?</td><td>Allows private EC2s outbound HTTPS (:443) for SSM Agent, S3 downloads, and npm ci.</td></tr>
      <tr><td>6</td><td>Does customer traffic use NAT Gateway?</td><td>No—user traffic goes IGW &rarr; public ALB &rarr; private EC2 directly.</td></tr>
      <tr><td>7</td><td>Why ALB port 80 and Express port 3000?</td><td>Browsers use standard port 80; Node runs securely as non-root ec2-user on port 3000.</td></tr>
      <tr><td>8</td><td>How does ALB switch Blue&harr;Green?</td><td>scripts/deploy.sh calls aws elbv2 modify-listener swapping weights 100/0 &harr; 0/100.</td></tr>
      <tr><td>9</td><td>Why does URL stay identical after switch?</td><td>DNS points to the static ALB; only backend target group weights swap behind the listener.</td></tr>
      <tr><td>10</td><td>Does high traffic trigger Blue&rarr;Green switch?</td><td>No! Load balancing distributes traffic; only a validated pipeline release switches slots.</td></tr>
      <tr><td>11</td><td>Does ALB auto-failover to Green if Blue dies?</td><td>No—weight-0 target groups receive zero traffic until listener weights are changed.</td></tr>
      <tr><td>12</td><td>Why isn't Blue always v1 &amp; Green v2?</td><td>They are interchangeable slots; v2.0.0 deployed to Blue after Green served v1.0.0.</td></tr>
      <tr><td>13</td><td>How did SAVE10 work when v2 went to Blue?</td><td>store.js reads release.json feature flags/version from /version, not environment color.</td></tr>
      <tr><td>14</td><td>Why does cart survive traffic switching?</td><td>Cart &amp; coupon live in browser localStorage under the same ALB origin.</td></tr>
      <tr><td>15</td><td>Is there a database?</td><td>No RDS/DynamoDB; static catalogue + simulated checkout to avoid unnecessary costs.</td></tr>
      <tr><td>16</td><td>Why use GitHub Actions + SSM instead of CodeDeploy?</td><td>CodeDeploy threw SubscriptionRequiredException on the AWS Free account plan.</td></tr>
      <tr><td>17</td><td>Are buildspec.yml and appspec.yml executed?</td><td>No—retained from initial AWS-native plan; active CI/CD uses deploy.yml and deploy.sh.</td></tr>
      <tr><td>18</td><td>Where is manual approval?</td><td>Not implemented yet (documented gap); added easily via GitHub production Environment.</td></tr>
      <tr><td>19</td><td>How does GitHub authenticate to AWS?</td><td>Keyless OIDC JWT exchanged via STS AssumeRoleWithWebIdentity (zero static keys).</td></tr>
      <tr><td>20</td><td>What OIDC bug did you solve?</td><td>GitHub's use_immutable_subject=true added numeric IDs to sub; updated github-oidc.tf trust.</td></tr>
      <tr><td>21</td><td>Why store artifacts in S3?</td><td>Private, AES-256 encrypted, versioned storage for immutable commit-tagged tarballs.</td></tr>
      <tr><td>22</td><td>Why exclude node_modules from tarball?</td><td>Avoids OS binary mismatches and keeps bundle ~67 KB; EC2 runs npm ci --omit=dev.</td></tr>
      <tr><td>23</td><td>Why SSM instead of SSH?</td><td>Zero port 22, zero .pem keys, works over outbound HTTPS with IAM audit trails.</td></tr>
      <tr><td>24</td><td>How does EC2 get Instance ID &amp; AZ?</td><td>Via IMDSv2 session-token queries into /etc/deployshield.env during deployment.</td></tr>
      <tr><td>25</td><td>Why ignore_changes on ALB listener in Terraform?</td><td>Prevents terraform apply from overwriting runtime Blue-Green weights back to Blue=100.</td></tr>
      <tr><td>26</td><td>Why is Terraform state local?</td><td>Single-developer academic scope (excluded by .gitignore); teams use S3 + locking.</td></tr>
      <tr><td>27</td><td>How did you fix unstyled HTML over HTTP?</td><td>Disabled Helmet upgradeInsecureRequests &amp; HSTS for HTTP demo; HTTPS required in prod.</td></tr>
      <tr><td>28</td><td>How many tests run in CI?</td><td>11 Jest + Supertest tests (all passing) plus npm audit --omit=dev --audit-level=high (0 vulns).</td></tr>
      <tr><td>29</td><td>How do you prevent bootstrap.js false positives?</td><td>deploy.sh asserts /version release !== 'bootstrap' and matches commit SHA &amp; DEPLOY_ENV.</td></tr>
      <tr><td>30</td><td>Pre-switch rejection vs Post-switch rollback?</td><td>Pre-switch 503 aborts before ALB change (Run 49124631894); Post-switch restores weights (Run 49124822731).</td></tr>
      <tr><td>31</td><td>Does monitor.html trigger deploys?</td><td>No—strictly read-only polling /api/info &amp; /health; labels browser samples separately from ALB weights.</td></tr>
      <tr><td>32</td><td>What did k6 live transition test measure?</td><td>17,970 requests at 25 VUs (95s), 0 failed (0.00%), 32.22 ms avg, 40.94 ms p95, 1,417 v1 &rarr; 2,177 v2.</td></tr>
      <tr><td>33</td><td>Can you claim zero downtime universally?</td><td>No—only zero failed requests during our measured 95-second synthetic test window.</td></tr>
      <tr><td>34</td><td>What is in CloudWatch?</td><td>Dashboard DeployShield-Production + alarms for Target 5XX &gt; 5 and Latency &gt; 1.0s (no SNS yet).</td></tr>
      <tr><td>35</td><td>Does CloudWatch trigger rollback?</td><td>No—pipeline post-switch validation in scripts/deploy.sh triggers rollback.</td></tr>
      <tr><td>36</td><td>What if an ASG replaces a dead EC2?</td><td>It boots bootstrap.js (documented limitation; S3 latest pointer auto-restore is future work).</td></tr>
      <tr><td>37</td><td>What if AZ-1a fails?</td><td>Users continue via AZ-1b ALB/EC2; only single NAT outbound HTTPS is impacted.</td></tr>
      <tr><td>38</td><td>What does .gitattributes do?</td><td>Enforces LF line endings on *.sh and *.yml so Linux bash scripts don't fail on CRLF.</td></tr>
      <tr><td>39</td><td>Highest cost AWS resources?</td><td>NAT Gateway (~$33–36/mo), ALB (~$17–20/mo), and 4 running t3.micro EC2s (~$30–34/mo).</td></tr>
      <tr><td>40</td><td>Post-viva cleanup plan?</td><td>Run terraform -chdir=infrastructure destroy (S3 force_destroy=true) and verify zero running resources.</td></tr>
    </tbody>
  </table>
  <h3>Essential Terminal Verification Commands</h3>
  {code_block('''cd E:\\DevOps\\DeployShield; $env:AWS_PROFILE="deployshield"; $env:AWS_DEFAULT_REGION="ap-south-1"
aws elbv2 describe-listeners --listener-arns "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/a264e1807d5cfa58/3f53acebf96dcac9" --query "Listeners[0].DefaultActions[0].ForwardConfig.TargetGroups"
aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].[InstanceId,Tags[?Key=='Name'].Value|[0],PrivateIpAddress,Placement.AvailabilityZone]" --output table
npm test; terraform -chdir=infrastructure validate
$env:VUS="15"; $env:DURATION="90s"; E:\\Tools\\k6\\k6.exe run load-tests/blue-green-test.js''')}
</div>
</body>
</html>
"""
