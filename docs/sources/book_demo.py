"""Builds the standalone 5-10 page Live Demonstration Guide PDF HTML source."""
from helpers import code_block, hinglish_box, viva_box, warn_box

def build_demo_html() -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>DeployShield — Live Demonstration Guide</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<div class="cover" style="min-height: 245mm;">
  <div>
    <span class="cover-badge">Evaluation Day Playbook · 10–15 Minute Live Demo</span>
    <h1>DeployShield: Live Viva Demonstration Guide</h1>
    <p class="subtitle">Pre-Flight Checklist, 3-Terminal Load-Test Cutover, Dynamic Commands, Interruptions &amp; Video Script</p>
    <div class="cover-grid">
      <div class="cover-card"><div class="lbl">Storefront URL</div><div class="val">http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</div></div>
      <div class="cover-card"><div class="lbl">Monitor URL</div><div class="val">http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/monitor.html</div></div>
      <div class="cover-card"><div class="lbl">GitHub Actions</div><div class="val">github.com/ROCKSTARAK12/Deploy-Shield/actions</div></div>
      <div class="cover-card"><div class="lbl">CloudWatch Console</div><div class="val">ap-south-1 &rarr; Dashboards &rarr; DeployShield-Production</div></div>
    </div>
    {warn_box("Before You Start: Never Assume Blue Is Active!",
      "<p>Because our bidirectional engine flips Blue &harr; Green on every deployment, always check the live ALB weights and <code>/version</code> right before speaking so you state the active slot accurately.</p>"
    )}
  </div>
  <div class="cover-footer">
    <strong>Verified Healthy State:</strong> Both Blue and Green ASGs have 2/2 healthy targets; production stays live and ready for live traffic switching.
  </div>
</div>

<div class="chapter">
  <div class="chapter-tag">Step 0 · Pre-Flight Checklist</div>
  <h1 class="ch-title">Open These Tabs, Files &amp; Terminals 5 Minutes Early</h1>
  <ul>
    <li><strong>Browser Tab 1:</strong> ShopShield Storefront (<code>http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</code>) — add 1 item to cart beforehand to demonstrate cart persistence!</li>
    <li><strong>Browser Tab 2:</strong> DeployShield Monitor (<code>.../monitor.html</code>)</li>
    <li><strong>Browser Tab 3:</strong> GitHub Repository Actions Tab (<code>ROCKSTARAK12/Deploy-Shield/actions</code>)</li>
    <li><strong>Browser Tab 4:</strong> AWS EC2 Console (<code>ap-south-1</code>) &rarr; Load Balancers &amp; Target Groups</li>
    <li><strong>Browser Tab 5:</strong> AWS CloudWatch Console &rarr; Dashboards &rarr; <code>DeployShield-Production</code></li>
    <li><strong>VS Code Tabs:</strong> <code>app/server.js</code>, <code>scripts/deploy.sh</code>, <code>.github/workflows/deploy.yml</code>, <code>infrastructure/alb.tf</code>, <code>infrastructure/github-oidc.tf</code></li>
  </ul>
  <h3>Initialize All 3 PowerShell Terminals</h3>
  {code_block('''cd "E:\\DevOps\\DeployShield"
$env:AWS_PROFILE = "deployshield"
$env:AWS_DEFAULT_REGION = "ap-south-1"
$env:TEMP = "E:\\TerraformTemp"
$env:TMP = "E:\\TerraformTemp"''')}
  <h3>Dynamic Active-Slot Check (Run in Terminal 2)</h3>
  {code_block('''aws elbv2 describe-listeners --listener-arns "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/a264e1807d5cfa58/3f53acebf96dcac9" --query "Listeners[0].DefaultActions[0].ForwardConfig.TargetGroups"
(Invoke-WebRequest -Uri "http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/version" -UseBasicParsing).Content''')}
</div>

<div class="chapter">
  <div class="chapter-tag">Part A · Live Walkthrough (0:00–5:00)</div>
  <h1 class="ch-title">Storefront, AWS Infra &amp; Synthetic Load Setup</h1>

  <h2>Step 1 (0:00–1:30): Storefront &amp; Business Problem</h2>
  <ul>
    <li><strong>Do / Show:</strong> Open Tab 1 (ShopShield). Search "mouse", filter "Audio", add Studio Wireless Headphones (₹4,499), open Bag, apply <code>SAVE10</code> (Total ₹4,049), reload page showing cart &amp; coupon preserved in <code>localStorage</code>.</li>
    <li><strong>Say (English):</strong> <em>"This is ShopShield, our live e-commerce store on AWS. If a customer is checking out during a sale, updating servers directly causes downtime. We deploy to an isolated standby fleet first, keeping the cart intact in localStorage."</em></li>
    <li><strong>Hinglish Meaning:</strong> Pehle customer storefront aur cart dikhao taaki professor samjhein ki yeh asli business app hai, sirf static hello-world nahi.</li>
    <li><strong>Likely Interruption:</strong> <em>"Where is the cart stored?"</em> &rarr; <em>"In browser localStorage scoped to the ALB origin, avoiding RDS database costs while surviving Blue-Green switches."</em></li>
  </ul>

  <h2>Step 2 (1:30–3:30): Monitor &amp; Real AWS Infrastructure</h2>
  <ul>
    <li><strong>Do / Show:</strong> Switch to Tab 2 (<code>/monitor.html</code>). Then run in Terminal 2:</li>
  </ul>
  {code_block('''aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].[InstanceId,Tags[?Key=='Name'].Value|[0],PrivateIpAddress,Placement.AvailabilityZone]" --output table
aws elbv2 describe-target-health --target-group-arn "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-tg/e7c696f982d4491f" --query "TargetHealthDescriptions[].[Target.Id,TargetHealth.State]" --output table
aws elbv2 describe-target-health --target-group-arn "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-green-tg/61a4e478d673ba04" --query "TargetHealthDescriptions[].[Target.Id,TargetHealth.State]" --output table
terraform -chdir=infrastructure validate''')}
  <ul>
    <li><strong>Say (English):</strong> <em>"All 4 t3.micro instances sit in private subnets across ap-south-1a and ap-south-1b with zero public IPs. One ASG serves 100% weight while the other sits healthy at weight 0."</em></li>
  </ul>
</div>

<div class="chapter">
  <div class="chapter-tag">Part B · Live Load-Test &amp; Release Cutover (3:30–8:30)</div>
  <h1 class="ch-title">Live Traffic + Automated CI/CD Switch</h1>

  <h2>Step 3 (3:30–4:30): Start Synthetic Traffic in Terminal 1</h2>
  {code_block('''$env:VUS = "15"; $env:DURATION = "90s"
E:\\Tools\\k6\\k6.exe run load-tests/blue-green-test.js''')}
  <ul>
    <li><strong>Say (English):</strong> <em>"k6 is now sending real synthetic HTTP traffic to our ALB across 5 endpoints. Notice that high traffic alone will NOT switch Blue to Green—only our CI/CD release pipeline switches environments."</em></li>
  </ul>

  <h2>Step 4 (4:30–7:00): Trigger Release &amp; Narrate Pipeline</h2>
  <ul>
    <li><strong>Do / Show:</strong> In Tab 3 (GitHub Actions), open <strong>DeployShield Blue-Green CI/CD</strong> &rarr; <strong>Run workflow</strong> (keep both inputs <code>false</code>) &rarr; click into the live run!</li>
    <li><strong>While CI Runs (~65s), Narrate:</strong> (1) 11 Jest tests + <code>npm audit</code>; (2) Keyless OIDC token exchange; (3) S3 tarball upload; (4) SSM Run Command deploying to whichever slot currently has weight 0; (5) Localhost &amp; ALB TargetHealth checks; (6) <code>modify-listener</code> swap.</li>
    <li><strong>Verify After Switch:</strong> Show <code>k6</code> completing with <strong>0.00% failed requests</strong> and both <code>blue_responses</code> and <code>green_responses</code> counters > 0! Refresh <code>/monitor.html</code> to show the flipped active slot, and refresh ShopShield to prove the bag remained intact!</li>
  </ul>
</div>

<div class="chapter">
  <div class="chapter-tag">Part C · Failure Protection, Rollback &amp; CloudWatch (8:30–12:00)</div>
  <h1 class="ch-title">Rejection, Rollback, CloudWatch &amp; Video Script</h1>

  <h2>Step 5: Failure Protection &amp; Rollback Evidence</h2>
  <p>Show the two verified GitHub Actions failure runs (or trigger live if time permits):</p>
  <ul>
    <li><strong>Scenario 1 — Pre-Switch 503 Rejection (Run <code>49124631894</code>):</strong> <code>force_unhealthy=true</code> returned HTTP <code>503</code> on standby; <code>deploy.sh</code> aborted before touching ALB; production stayed 100% healthy.</li>
    <li><strong>Scenario 2 — Post-Switch Rollback (Run <code>49124822731</code>):</strong> Standby healed and took traffic, simulated post-switch check failed, and <code>rollback_listener()</code> restored original ALB weights in ~6 seconds.</li>
  </ul>

  <h2>Step 6: CloudWatch &amp; Fallback Protocol</h2>
  <ul>
    <li>Open Tab 5 (<code>DeployShield-Production</code>) to show RequestCount spikes, ~2 ms TargetResponseTime, Blue/Green HealthyHostCount, and both <code>OK</code> alarms.</li>
    <li><strong>If Live CI Runner Delays:</strong> Show saved logs in <code>docs/TEST_REPORT.md</code> and exported <code>load-tests/results/transition-v1-to-v2.json</code> (never claim recorded logs are happening live!).</li>
  </ul>

  <h2>5-Minute Screen-Recording Script (For UC03 Video Deliverable)</h2>
  <ol>
    <li><strong>0:00–0:45:</strong> Show ShopShield <code>/</code> (add item to cart) + <code>/monitor.html</code> + current ALB weights via CLI.</li>
    <li><strong>0:45–2:30:</strong> Start <code>k6</code> (15 VUs, 90s) + trigger healthy GitHub Actions dispatch; narrate OIDC &rarr; S3 &rarr; SSM &rarr; ALB switch; show <code>k6</code> 0% error &amp; flipped <code>/monitor.html</code>.</li>
    <li><strong>2:30–3:45:</strong> Run <code>force_unhealthy=true</code> dispatch (or walk through Run <code>49124631894</code> logs) proving pre-switch <code>503</code> rejection and untouched live site.</li>
    <li><strong>3:45–5:00:</strong> Run <code>simulate_post_switch_failure=true</code> dispatch (or Run <code>49124822731</code> logs) proving automatic ALB restoration + CloudWatch <code>DeployShield-Production</code> dashboard.</li>
  </ol>
</div>
</body>
</html>
"""
