from helpers import code_block, hinglish_box, viva_box, warn_box, tip_box

def mock_table(title: str, subtitle: str, rows: list) -> str:
    trs = []
    for i, (prof, ans, note) in enumerate(rows, 1):
        trs.append(f"<tr><td style='width:6%'><strong>{i}</strong></td><td style='width:34%'><strong>Professor:</strong> {prof}</td><td style='width:40%'><strong>Student:</strong> <em>\"{ans}\"</em></td><td style='width:20%'>{note}</td></tr>")
    return f"""
<h2>{title}</h2>
<p>{subtitle}</p>
<table>
  <thead><tr><th>#</th><th>Professor's Cross-Question / Task</th><th>Ideal Honest Answer</th><th>Viva Tip</th></tr></thead>
  <tbody>{''.join(trs)}</tbody>
</table>
"""

def build_part5() -> str:
    parts = []

    # =========================================================================
    # CHAPTER 24 — STRICT MOCK VIVA (3 INTERVIEWS)
    # =========================================================================
    mv1 = [
        ("What is the name of your project and what problem does it solve?",
         "My project is DeployShield for the ShopShield e-commerce app. It solves deployment downtime by running Blue and Green environments behind an ALB so new versions are tested before users see them.",
         "Start simple and clear."),
        ("Show me the live website. Is this just static HTML?",
         "No Sir, it runs on Node.js and Express with REST APIs (/health, /version, /api/info) and dynamic cart, search, filters, and v2.0.0 SAVE10 coupon logic.",
         "Show / and /monitor.html."),
        ("What is DevOps in simple words?",
         "DevOps automates building, testing, and deploying software safely by combining development and operations workflows.",
         "Keep it 1 sentence."),
        ("Why did you build two environments—Blue and Green?",
         "So one serves 100% live customers while the other receives and validates the new release with zero user impact.",
         "Connect to festival sale analogy."),
        ("What does the Application Load Balancer do?",
         "It receives user requests on port 80 and routes them to whichever Target Group currently has weight 100.",
         "Mention port 80 -> 3000."),
        ("Where are your EC2 servers running? Mumbai or US?",
         "In ap-south-1 (Mumbai) across two Availability Zones: ap-south-1a and ap-south-1b.",
         "Multi-AZ proof."),
        ("Why are there 4 EC2 instances instead of 2?",
         "Two instances in Blue ASG and two in Green ASG so both fleets are Multi-AZ.",
         "Don't confuse with 4 in one ASG."),
        ("What is GitHub Actions doing in this project?",
         "On every push to main, it runs npm ci, 11 Jest tests, npm audit, authenticates via OIDC, and runs scripts/deploy.sh.",
         "Show Actions tab."),
        ("Why use S3? Can't GitHub push directly to EC2?",
         "Private EC2s have no public IPs or SSH. Uploading a versioned archive to S3 lets EC2 pull it securely over HTTPS via SSM.",
         "Security + private subnet reason."),
        ("What happens if the new release fails health checks?",
         "deploy.sh aborts before changing ALB weights, so live production continues serving customers uninterrupted.",
         "Pre-switch rejection."),
        ("And what if something breaks after switching?",
         "rollback_listener restores the saved original ALB listener weights and verifies the prior slot is healthy again.",
         "Show Run 49124822731."),
        ("Is your shopping cart stored in a database?",
         "No Sir, we avoided RDS costs by storing the cart in browser localStorage, which stays intact across Blue-Green switches.",
         "Honest & clear."),
        ("Why does the URL not change when switching Blue to Green?",
         "Because users always connect to the static ALB DNS; only the backend target group weights swap behind the listener.",
         "Core ALB concept."),
        ("What monitoring tool do you use?",
         "Both our custom /monitor.html app dashboard and AWS CloudWatch dashboard DeployShield-Production.",
         "Mention both layers."),
        ("What will you do with these AWS resources after the viva?",
         "Run terraform -chdir=infrastructure destroy following docs/CLEANUP_GUIDE.md so promotional credits aren't wasted.",
         "Mandatory hygiene check!"),
    ]

    mv2 = [
        ("Open infrastructure/alb.tf. Explain why lifecycle ignore_changes is on default_action.",
         "Line 77 sets ignore_changes = [default_action] because scripts/deploy.sh swaps weights at runtime; without it, terraform apply would reset weights to Blue=100.",
         "Point to alb.tf:76-78."),
        ("How many Auto Scaling Groups do you have, and why not one ASG with 4 instances?",
         "Two ASGs (deployshield-blue-asg and deployshield-green-asg). One ASG couldn't isolate Blue vs Green target groups or protect production during standby restarts.",
         "Follow-up on ASG isolation."),
        ("What happens when the inactive (Green) fleet fails /health?",
         "scripts/validate_service.sh retries 20 times, gets HTTP 503, exits 1, and deploy.sh stops before modify-listener.",
         "Reference Run 49124631894."),
        ("How does deploy.sh know which environment is production right now?",
         "It queries aws elbv2 describe-listeners, compares Blue vs Green weights via jq, and targets whichever slot has lower weight (0).",
         "Show lines 44-70 of deploy.sh."),
        ("Why did you install Node packages on EC2 via npm ci --omit=dev instead of zipping node_modules?",
         "To keep the S3 archive tiny (~67 KB), ensure deterministic lockfile installs, and exclude devDependencies like Jest from production.",
         "Show scripts/deploy.sh."),
        ("Explain your VPC Security Groups. Can you SSH into an EC2 instance?",
         "No Sir. Private subnets have no IGW route or public IP, and app-sg accepts only TCP 3000 from alb-sg plus outbound TCP 443 via NAT Gateway.",
         "Show infrastructure/security.tf."),
        ("Run a CLI command right now to show me SSM connectivity of all 4 instances.",
         "Sure Sir: aws ssm describe-instance-information --query 'InstanceInformationList[].[InstanceId,PingStatus,IPAddress]' --output table.",
         "Execute live cleanly!"),
        ("Open app/server.js. Why is strictTransportSecurity false and upgradeInsecureRequests null?",
         "Because our demo ALB serves HTTP on port 80; Helmet defaults forced browsers to upgrade CSS/JS to HTTPS and broke styling.",
         "Mention HTTPS needed in prod."),
        ("Why did your v2.0.0 release deploy to Blue instead of Green, and how did SAVE10 still work?",
         "Because Green was serving v1.0.0 at weight 100 from the previous run, so deploy.sh targeted standby Blue. store.js unlocks SAVE10 from release.json features/version, not environment color.",
         "Huge architectural strength!"),
        ("What is the difference between aws_iam_role.github_actions trust policy and permission policy?",
         "Trust policy (AssumeRoleWithWebIdentity) verifies GitHub's OIDC JWT audience and immutable main-branch sub; permission policy scopes S3 releases/*, tagged SSM SendCommand, and listener modify.",
         "Open github-oidc.tf."),
        ("How did you solve GitHub's OIDC error during your build?",
         "GitHub enabled use_immutable_subject=true on the repo, adding numeric IDs to sub. We queried the GitHub OIDC API and added that exact immutable sub to github-oidc.tf.",
         "Real debugging story!"),
        ("Explain how IMDSv2 works in your deployment script.",
         "The EC2 script sends a PUT to 169.254.169.254/latest/api/token for a session token, then passes X-aws-ec2-metadata-token to read instance-id and availability-zone into /etc/deployshield.env.",
         "Show deploy.sh lines 134-146."),
        ("What does your k6 script measure, and what were the exact numbers during cutover?",
         "25 VUs for 95s hit 5 endpoints: 17,970 total HTTP requests, 0 failed (0.00%), 32.22 ms avg, 40.94 ms p95, capturing 1,417 v1 responses transitioning to 2,177 v2 responses.",
         "Never guess—state exact numbers!"),
        ("If k6 generates 25 VUs, why didn't Green scale to 4 instances?",
         "Because our ASGs have static desired_capacity=2 with no target-tracking scaling policy attached, and Blue-Green never switches automatically on load.",
         "Never bluff!"),
        ("Show me where rollback happens in scripts/deploy.sh.",
         "Lines 221-248 define rollback_listener(), which passes ORIGINAL_FORWARD_CONFIG back to aws elbv2 modify-listener and verifies public /version returns ACTIVE_ENV.",
         "Point to exact function."),
    ]

    mv3 = [
        ("Your assigned use case UC03 lists CodePipeline, CodeBuild, and CodeDeploy as mandatory. Why should I award marks when CodeDeploy isn't running?",
         "Sir, CodeDeploy returned SubscriptionRequiredException on my AWS Free account plan. Instead of bypassing Blue-Green or faking it, we built the identical Blue-Green workflow—S3 artifacts, multi-AZ standby validation, ALB weighted switching, and rollback—with GitHub Actions OIDC and SSM, and honestly documented CodeDeploy/buildspec/appspec as inactive. I respectfully request your consideration of this substitution.",
         "Humble, transparent, technically sound."),
        ("Where is your manual production approval gate required by UC03 Task 4?",
         "Honest answer, Sir: it is not implemented in deploy.yml right now; pushes to main deploy automatically. To close this gap, we can create a 'production' GitHub Environment with Required Reviewers and update the OIDC sub trust claim.",
         "Do NOT claim it exists!"),
        ("Your CloudWatch alarms exist, but Criterion 6 asks for 'alarms with notifications'. Where is SNS?",
         "SNS email/SMS notifications are not attached to the two alarms yet—that is another honest gap I have documented. Currently alarms evaluate in CloudWatch only.",
         "Acknowledge cleanly."),
        ("Your Git history has 11 commits all on main. Where is your branching strategy?",
         "All commits were pushed directly to main during solo development; adding feature/* branches with pull-request status checks is the clean fix.",
         "Own the gap directly."),
        ("If I terminate one Blue EC2 instance right now, will the replacement instance serve ShopShield v2.0.0?",
         "No Sir—honestly, user-data.sh still starts bootstrap.js (release: bootstrap) on newly launched instances. Although deploy.sh writes latest-blue.json to S3, wiring boot-time restore in user-data.sh is a documented limitation.",
         "Never claim auto-restore works!"),
        ("Do your CloudWatch alarms trigger automatic rollback?",
         "No Sir. Rollback is triggered by pipeline post-switch validation inside scripts/deploy.sh, not by CloudWatch alarms.",
         "Clear distinction."),
        ("You claimed 'zero downtime'. Can you prove your app can never drop a request?",
         "I do not claim infinite zero downtime. I state only what we measured: 0 failed requests out of 17,970 requests across our 95-second 25-VU live cutover test.",
         "Scientific accuracy!"),
        ("Why did browser console show a Cross-Origin-Opener-Policy warning on your live URL?",
         "Because the ALB serves plain HTTP (:80) rather than HTTPS (:443), so Chromium ignores COOP on non-HTTPS origins. Adding Route 53 + ACM HTTPS fixes it in production.",
         "Shows deep HTTP/security awareness."),
        ("Is your IAM role truly least-privilege when DescribeAutoScalingGroups uses Resource='*'?",
         "Read-only describe APIs require Resource='*' in AWS, whereas mutating actions are scoped: S3 to releases/*, ModifyListener to our exact listener ARN, and SSM SendCommand EC2s to Project=deployshield.",
         "Precise IAM distinction."),
        ("What happens if both Blue instances fail simultaneously right now?",
         "ALB will NOT auto-failover to Green because Green's listener weight is 0—users would get 503 until weights are switched manually or via pipeline.",
         "Exact ALB behavior."),
        ("Why is your Terraform state local instead of in S3 with DynamoDB locking?",
         "For a single-developer academic project, local state (excluded via .gitignore) was sufficient; multi-engineer production requires an encrypted S3 backend with state locking.",
         "Acknowledge trade-off."),
        ("Look at cicd.tf—why are there CodeBuild and CodePipeline IAM roles left behind?",
         "They remain from our initial AWS-native Terraform apply before CodeDeploy's subscription restriction; they hold no active pipeline triggers and incur zero cost.",
         "Don't pretend they are active."),
        ("If your NAT Gateway in ap-south-1a fails, does the website go down?",
         "Customer browsing through ALB -> ap-south-1b continues normally, but private EC2s lose outbound HTTPS for new deployments (SSM/S3/npm) because only one NAT Gateway exists.",
         "Know exact blast radius."),
        ("Did you write every single line of code by hand without any assistance?",
         "No Sir—I designed and drove the architecture, AWS account setup, Terraform provisioning, debugging, and live verification, while leveraging AI coding assistance and GitHub automation for implementation speed, and I understand and can explain every file and command in the repository.",
         "100% honest attribution."),
        ("If you had one more week before production launch, what are your top 3 fixes?",
         "1) Route 53 + ACM HTTPS (:443) and re-enable Helmet HSTS; 2) GitHub Environment manual approval + feature-branch PRs + SNS alarm notifications; 3) Boot-time release restore from S3 in user-data.sh + remote Terraform S3 state.",
         "Senior engineer roadmap!"),
    ]

    parts.append('<div class="chapter"><div class="chapter-tag">Chapter 24 · Interactive Interview Simulation</div><h1 class="ch-title">Three Complete Strict Mock Vivas</h1>')
    parts.append(mock_table("Mock Viva 1: Beginner-Friendly Professor (15 Questions)", "Focus: core concepts, clarity, and avoiding jargon confusion.", mv1))
    parts.append(mock_table("Mock Viva 2: Technical Deep-Dive Professor (15 Questions)", "Focus: exact files, CLI commands, OIDC, IMDSv2, ALB, and k6 numbers.", mv2))
    parts.append(mock_table("Mock Viva 3: Strict Gap-Finding Professor (15 Questions)", "Focus: syllabus substitutions, missing features, honesty, and production trade-offs.", mv3))
    parts.append("</div>")

    # =========================================================================
    # CHAPTER 25 — COST OPTIMIZATION AND RESOURCE CLEANUP
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 25</div>
  <h1 class="ch-title">Cost Optimization, Estimates &amp; Resource Cleanup</h1>

  <p><strong>Calculation Date:</strong> <code>2026-12-13</code> · <strong>Region:</strong> <code>ap-south-1</code> (Mumbai) · <strong>Assumptions:</strong> Indicative standard on-demand AWS public pricing estimates for 730 hrs/month with ~10 GB monthly data processing, excluding AWS Free Tier discounts or promotional credits.</p>

  <table>
    <thead><tr><th>Resource</th><th>Qty / Spec</th><th>Est. Monthly Cost (USD)</th><th>Cost Driver &amp; Trade-Off</th></tr></thead>
    <tbody>
      <tr><td><strong>NAT Gateway + EIP</strong></td><td>1 NAT GW in <code>ap-south-1a</code></td><td>~$33–$36 / mo (~$0.045/hr + data)</td><td>Single NAT chosen to save ~$33/mo vs Multi-AZ NAT.</td></tr>
      <tr><td><strong>Application Load Balancer</strong></td><td>1 ALB + minimal LCUs</td><td>~$17–$20 / mo (~$0.0225/hr + LCU)</td><td>Shared single ALB for both Blue &amp; Green TGs saves cost.</td></tr>
      <tr><td><strong>EC2 <code>t3.micro</code> (Blue + Green)</strong></td><td>4 instances (24/7)</td><td>~$30–$34 / mo (~$0.0112/hr each in BOM)</td><td>2x standby cost is the price of instant Blue-Green readiness.</td></tr>
      <tr><td><strong>EBS <code>gp3</code> Volumes</strong></td><td>4 &times; 8 GB (32 GB total)</td><td>~$2.80 / mo</td><td>Encrypted root storage.</td></tr>
      <tr><td><strong>Public IPv4 Addresses</strong></td><td>1 EIP (NAT) + ALB ENIs</td><td>~$3.60+ / mo (~$0.005/hr per public IPv4)</td><td>EC2s in private subnets save 4 public IPv4 fees!</td></tr>
      <tr><td><strong>S3, CloudWatch, IAM, SSM</strong></td><td>&lt;1 MB S3, 1 dash, 2 alarms</td><td>~$0.00–$0.50 / mo</td><td>Within free allowances at demo scale.</td></tr>
      <tr><td><strong>Estimated Total (if left 24/7)</strong></td><td>Full running stack</td><td><strong>~$86–$97 / month (~$0.12–$0.13/hr)</strong></td><td>Short 3-day demo consumes only ~$9–$10 of promo credits!</td></tr>
    </tbody>
  </table>

  """ + warn_box("Do NOT Run Cleanup Before Tomorrow's Viva!",
    "<p>Kal evaluation aur demo complete hone ke <strong>baad</strong> hi cleanup run karein (Criterion 7 expects post-demo resource cleanup evidence):</p>" +
    code_block("""cd E:\\DevOps\\DeployShield
$env:AWS_PROFILE = "deployshield"; $env:AWS_DEFAULT_REGION = "ap-south-1"
$env:TEMP = "E:\\TerraformTemp"; $env:TMP = "E:\\TerraformTemp"
terraform -chdir=infrastructure plan -destroy
terraform -chdir=infrastructure destroy   # force_destroy=true purges versioned S3 bucket too!""") +
    "<p>Destroy ke baad AWS Console / CLI se verify karein ki 0 running EC2s, 0 ALBs, aur 0 NAT Gateways/unattached EIPs bache hain.</p>"
  ) + """
</div>
""")

    # =========================================================================
    # CHAPTER 26 — FINAL PROJECT LIMITATIONS AND FUTURE IMPROVEMENTS
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 26</div>
  <h1 class="ch-title">Honest Project Limitations &amp; Future Roadmap</h1>

  <table>
    <thead><tr><th>Current Implementation</th><th>Honest Limitation</th><th>Production Improvement</th><th>What to Say in Viva</th></tr></thead>
    <tbody>
      <tr><td>HTTP :80 ALB</td><td>No HTTPS/TLS; Chromium logs COOP header notice</td><td>Route 53 + ACM cert + ALB :443 + Helmet HSTS</td><td>"Demo uses HTTP on ALB DNS; production adds ACM TLS."</td></tr>
      <tr><td>Simulated checkout</td><td>No real payment gateway or order persistence</td><td>Razorpay/Stripe sandbox + DynamoDB/RDS</td><td>"Avoided payment compliance &amp; DB cost in demo."</td></tr>
      <tr><td>Browser <code>localStorage</code> cart</td><td>Cart doesn't sync across devices/browsers</td><td>ElastiCache Redis / DynamoDB session store</td><td>"Stays intact across Blue-Green on same origin."</td></tr>
      <tr><td>GitHub Actions + SSM</td><td>Replaces mandatory CodeDeploy/CodeBuild</td><td>Use CodeDeploy on paid/enterprise AWS account</td><td>"Replaced due to Free-plan SubscriptionRequiredException."</td></tr>
      <tr><td>Auto deploy on <code>main</code> push</td><td>No manual approval gate (UC03 Task 4 gap)</td><td>GitHub Environment <code>production</code> Required Reviewers</td><td>"Openly acknowledged gap, 2-min GitHub setting fix."</td></tr>
      <tr><td>Direct commits on <code>main</code></td><td>No feature branches or PR review workflow</td><td>Branch protection + feature/* PRs</td><td>"Solo demo speed; PR workflow needed for teams."</td></tr>
      <tr><td>Local <code>terraform.tfstate</code></td><td>No remote team state locking</td><td>S3 encrypted backend + lockfile/DynamoDB</td><td>"Excluded via .gitignore; S3 backend for teams."</td></tr>
      <tr><td>Single NAT Gateway (AZ-1a)</td><td>AZ-1a failure blocks private outbound HTTPS</td><td>1 NAT Gateway per AZ (or VPC Endpoints)</td><td>"Cost trade-off saving ~$33/mo."</td></tr>
      <tr><td>Read IAM uses <code>Resource="*"</code></td><td>Describe actions aren't resource-scoped</td><td>Keep mutating scoped; use VPC endpoints/SCPs</td><td>"Mutating S3, SSM EC2s, and ALB are strictly scoped."</td></tr>
      <tr><td>Static <code>desired_capacity=2</code></td><td>No CPU/ALB load auto-scaling policy</td><td>Target Tracking Policy (e.g., CPU 60%)</td><td>"ASGs auto-heal and maintain 2-AZ capacity only."</td></tr>
      <tr><td><code>user-data.sh</code> boots <code>bootstrap.js</code></td><td>ASG replacement doesn't auto-pull latest S3 release</td><td>Read <code>latest-&lt;env&gt;.json</code> in user-data / Golden AMI</td><td>"Documented limitation; avoided risky LT rebuild."</td></tr>
      <tr><td>Alarms without SNS</td><td>No email/SMS alert when 5XX/latency fires</td><td>Attach SNS topic + email/Slack webhook</td><td>"Alarms track metrics; SNS notifications pending."</td></tr>
      <tr><td>Pipeline-driven rollback</td><td>No CloudWatch-alarm Lambda rollback</td><td>EventBridge + Lambda listener revert on 5XX alarm</td><td>"Rollback verified via deploy.sh validation."</td></tr>
      <tr><td>App logs only in <code>journalctl</code></td><td>No centralized CloudWatch Logs group</td><td>Configure CloudWatch Agent log shipping</td><td>"EC2 role already has CloudWatchAgentServerPolicy."</td></tr>
      <tr><td>Unused <code>cicd.tf</code> resources</td><td>Legacy CodeBuild/CodeStar/IAM roles left in TF</td><td>Remove unused blocks after faculty sign-off</td><td>"Retained cleanly from initial design; zero cost."</td></tr>
    </tbody>
  </table>
</div>
""")

    # =========================================================================
    # CHAPTER 27 — LAST-MINUTE REVISION CHEAT SHEET
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 27 · Quick Revision</div>
  <h1 class="ch-title">Last-Minute Revision Cheat Sheet &amp; Memory Tricks</h1>

  <div class="two-col">
    <div class="box tip">
      <span class="box-title">Memory Tricks (Never Mix Up!)</span>
      <ul>
        <li><strong>"ALB routes traffic; ASG manages EC2 count."</strong></li>
        <li><strong>"S3 stores the release; SSM installs the release."</strong></li>
        <li><strong>"GitHub Actions orchestrates; OIDC authenticates without keys."</strong></li>
        <li><strong>"Health checks decide readiness; listener weights decide routing."</strong></li>
        <li><strong>"Load testing measures availability; it does NOT trigger switching."</strong></li>
        <li><strong>"Terraform creates infra; deploy.sh updates app versions."</strong></li>
        <li><strong>"Blue &amp; Green are slots; release.json controls v2 features."</strong></li>
        <li><strong>"Pre-switch 503 = Rejection; Post-switch fail = Rollback."</strong></li>
      </ul>
    </div>
    <div class="box hinglish">
      <span class="box-title">Exact Numbers to Remember</span>
      <ul>
        <li><strong>Region:</strong> <code>ap-south-1</code> (1a, 1b) · <strong>VPC:</strong> <code>10.0.0.0/16</code></li>
        <li><strong>Instances:</strong> 4 &times; <code>t3.micro</code> (2 Blue, 2 Green) · Port <code>3000</code></li>
        <li><strong>Tests:</strong> <code>11/11</code> Jest pass · <code>0</code> high/crit prod CVEs</li>
        <li><strong>k6 Live Cutover (25 VUs, 95s):</strong> <code>17,970</code> reqs, <strong><code>0</code> failed (0.00%)</strong>, <code>32.22 ms</code> avg, <code>40.94 ms</code> p95, <code>1,417 v1 &rarr; 2,177 v2</code></li>
        <li><strong>Runs:</strong> <code>49123970027</code> (B&rarr;G v1), <code>49124402578</code> (G&rarr;B v2), <code>49124631894</code> (503 reject), <code>49124822731</code> (rollback)</li>
        <li><strong>CloudWatch:</strong> <code>DeployShield-Production</code> (<code>18,204</code> req spike, <code>1.98 ms</code> backend)</li>
      </ul>
    </div>
  </div>

  <h3>Essential Demo Commands (Windows PowerShell)</h3>
""" + code_block("""# 1. Init env
cd E:\\DevOps\\DeployShield; $env:AWS_PROFILE="deployshield"; $env:AWS_DEFAULT_REGION="ap-south-1"

# 2. Check live ALB listener weights & public endpoints
aws elbv2 describe-listeners --listener-arns "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/a264e1807d5cfa58/3f53acebf96dcac9" --query "Listeners[0].DefaultActions[0].ForwardConfig.TargetGroups"
(Invoke-WebRequest "http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/version" -UseBasicParsing).Content

# 3. Show 4 EC2s, SSM Online status, and Target Health
aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].[InstanceId,Tags[?Key=='Name'].Value|[0],PrivateIpAddress,Placement.AvailabilityZone]" --output table
aws ssm describe-instance-information --query "InstanceInformationList[].[InstanceId,PingStatus,IPAddress]" --output table

# 4. Tests, Audit, Terraform Validate, and Live Load Test
npm test; npm audit --omit=dev --audit-level=high; terraform -chdir=infrastructure validate
$env:VUS="15"; $env:DURATION="90s"; E:\\Tools\\k6\\k6.exe run load-tests/blue-green-test.js""") + """

  <h3>Common Mistakes to Avoid Tomorrow</h3>
  <ul>
    <li>Never say "Blue is v1 and Green is v2" — say "Blue and Green are interchangeable slots; v2.0.0 is currently on Blue."</li>
    <li>Never say "High traffic switches Blue to Green" — say "Load balancing distributes traffic; CI/CD deployment switches slots."</li>
    <li>Never say "CodeDeploy is running" or "Manual approval is configured" — be transparent about the Free-plan substitution and gaps!</li>
    <li>Never commit <code>terraform.tfstate</code> or run <code>terraform destroy</code> before evaluation ends.</li>
  </ul>
</div>
""")
    return "\n".join(parts)
