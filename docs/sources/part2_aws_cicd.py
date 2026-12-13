from helpers import code_block, hinglish_box, viva_box, warn_box, tip_box, concept_card
from diagrams import svg_alb_weights, svg_oidc_sequence

def build_part2() -> str:
    parts = []

    # =========================================================================
    # CHAPTER 7 — APPLICATION LOAD BALANCER IN DEPTH
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 7</div>
  <h1 class="ch-title">Application Load Balancer (ALB) in Depth</h1>

  <p><strong>Load Balancing</strong> matlab ek traffic police officer jo aane wale customer requests ko multiple healthy backend servers mein barabar baantta hai. <strong>ALB</strong> (Layer 7 HTTP/HTTPS) URL paths aur headers samajhta hai; <strong>NLB</strong> (Layer 4 TCP/UDP) ultra-low latency raw packets handle karta hai; <strong>Classic LB</strong> purana legacy LB hai. Hamari Express HTTP web app ke liye ALB best fit hai.</p>

  <ul>
    <li><strong>Listener (Port 80 HTTP):</strong> ALB ka gate jo incoming traffic sunta hai (<code>aws_lb_listener.http</code>).</li>
    <li><strong>Target Groups (<code>deployshield-tg</code> &amp; <code>deployshield-green-tg</code>):</strong> Servers ke logical groups jin par port <code>3000</code> par traffic jaata hai.</li>
    <li><strong>Weighted Forwarding &amp; Stickiness:</strong> Listener dono Target Groups ko weights (<code>100</code> aur <code>0</code>) deta hai; <code>TargetGroupStickinessConfig.Enabled = false</code> hai taaki switch hote hi traffic turant naye slot par jaaye.</li>
    <li><strong>Connection Draining (<code>deregistration_delay = 30</code>):</strong> Target remove karne par ALB 30 seconds tak chal rahi requests complete hone deta hai (humne Phase D rolling update mein use kiya).</li>
  </ul>
""" + svg_alb_weights() + """
  <h2>Inside One Target Group vs Between Two Target Groups</h2>
  <p>Ek Target Group ke andar ALB 2 healthy instances (<code>ap-south-1a</code> aur <code>ap-south-1b</code>) ke beech round-robin distribution karta hai. Do Target Groups (Blue vs Green) ke beech routing <strong>Listener Weights</strong> se hoti hai (<code>100</code> vs <code>0</code>).</p>

  <div class="box warn">
    <span class="box-title">Critical Subtlety: Weighted Target Groups Do NOT Auto-Failover</span>
    <p>Agar Blue TG ka weight <code>100</code> aur Green TG ka <code>0</code> hai: (1) Agar 1 Blue instance fail ho toh ALB traffic doosre healthy Blue instance ko bhejega; (2) Agar <em>dono</em> Blue instances fail ho jaayein, toh ALB Green (weight 0) par automatic failover <strong>nahi</strong> karta—weight 0 ka matlab zero production traffic hai! Failover/switching hamara <code>scripts/deploy.sh</code> karta hai.</p>
  </div>

  <h3>Exact AWS CLI Listener Switch Command Explained</h3>
""" + code_block("""aws elbv2 modify-listener \\
  --region "ap-south-1" \\
  --listener-arn "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/.../3f53acebf96dcac9" \\
  --default-actions '[{"Type":"forward","ForwardConfig":{"TargetGroups":[{"TargetGroupArn":"<TARGET_TG>","Weight":100},{"TargetGroupArn":"<ACTIVE_TG>","Weight":0}],"TargetGroupStickinessConfig":{"Enabled":false}}}]'""") + """
  <p>Kyunki customer hamesha ALB ke DNS URL (<code>deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</code>) par request bhejta hai aur backend Target Group sirf ALB ke peeche swap hota hai, <strong>public website URL switch ke baad bhi bilkul same rehta hai</strong>.</p>
</div>
""")

    # =========================================================================
    # CHAPTER 8 — BLUE-GREEN DEPLOYMENT FROM BASIC TO ADVANCED
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 8</div>
  <h1 class="ch-title">Blue-Green Deployment From Basic to Advanced</h1>

  <table>
    <thead><tr><th>Strategy</th><th>How It Works</th><th>Downtime Risk</th><th>Rollback Speed</th><th>Extra Infra Cost</th></tr></thead>
    <tbody>
      <tr><td><strong>Recreate</strong></td><td>Stop old server, install new, start.</td><td>High (minutes)</td><td>Slow (reinstall old)</td><td>None (1x)</td></tr>
      <tr><td><strong>Rolling</strong></td><td>Update instances one-by-one behind LB.</td><td>Very low</td><td>Medium (reverse roll)</td><td>Minimal</td></tr>
      <tr><td><strong>Blue-Green (Ours)</strong></td><td>Deploy to full standby fleet, validate, switch ALB 100/0.</td><td>Near-zero (0% measured)</td><td>Instant (~5–12s LB switch)</td><td>2x servers (4 vs 2)</td></tr>
      <tr><td><strong>Canary</strong></td><td>Route 5–10% to new, monitor, then 100%.</td><td>Near-zero</td><td>Fast</td><td>1x–2x</td></tr>
      <tr><td><strong>A/B Testing</strong></td><td>Route by user segment/cookie to compare UX/metrics.</td><td>None</td><td>Instant</td><td>2x</td></tr>
    </tbody>
  </table>

  """ + hinglish_box("Blue & Green Are Logical Slots, NOT Version Names!",
    "Viva mein aksar student galti karta hai bolkar 'Blue = v1 aur Green = v2'. Galat! Blue aur Green sirf do slots ke naam hain. Shuru mein Blue par v1 tha, Run <code>49123970027</code> mein Green par v1 gaya, aur Run <code>49124402578</code> mein <strong>Blue par v2.0.0</strong> deploy hua! Isiliye humne <code>SAVE10</code> feature ko <code>release.json</code> ke version/feature flag se joda, environment color se nahi!"
  ) + """

  <h2>13-Stage Deployment Timeline (Example: Launching SAVE10 v2.0.0)</h2>
  <table>
    <thead><tr><th>Stage</th><th>What Happens</th><th>Who / File</th><th>ALB Weights &amp; Customer View</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>Active slot serves live traffic</td><td>ALB + active ASG</td><td>Active=100, Standby=0 · Customers shop v1</td></tr>
      <tr><td>2</td><td>Developer enables <code>SAVE10</code> (<code>v2.0.0</code>)</td><td><code>release.json</code></td><td>No change in prod</td></tr>
      <tr><td>3</td><td>Commit &amp; push to <code>main</code></td><td><code>git push</code> (<code>c723aa8</code>)</td><td>Webhook starts GitHub Actions</td></tr>
      <tr><td>4</td><td>CI runs <code>npm ci</code>, 11 Jest tests, <code>npm audit</code></td><td><code>.github/workflows/deploy.yml</code></td><td>Fail &rarr; pipeline stops immediately</td></tr>
      <tr><td>5</td><td>Artifact <code>.tar.gz</code> uploaded to S3</td><td><code>scripts/deploy.sh</code> &rarr; S3</td><td>Immutable commit-keyed object</td></tr>
      <tr><td>6</td><td>SSM deploys to standby instances</td><td>AWS SSM + <code>start_server.sh</code></td><td>Standby restarts port 3000; prod untouched</td></tr>
      <tr><td>7</td><td>Standby localhost + ALB TargetHealth verified</td><td><code>validate_service.sh</code> + <code>deploy.sh</code></td><td>503 here = rejected pre-switch (Scenario 1)</td></tr>
      <tr><td>8</td><td>Approval Gate (if configured)</td><td><em>Not implemented (Rubric Gap)</em></td><td>Currently proceeds automatically</td></tr>
      <tr><td>9</td><td>ALB listener weights swapped</td><td><code>aws elbv2 modify-listener</code></td><td>Old=0, New=100; cart stays in <code>localStorage</code></td></tr>
      <tr><td>10</td><td>Public <code>/health</code>, <code>/</code>, <code>/version</code> checked</td><td><code>deploy.sh</code> (15&times;4s retries)</td><td>Fail &rarr; <code>rollback_listener()</code> restores weights</td></tr>
      <tr><td>11</td><td>New slot confirmed live</td><td><code>deploy.sh</code> updates S3 pointer</td><td>Customers see <code>SAVE10</code> banner</td></tr>
      <tr><td>12</td><td>Old slot stays healthy at weight 0</td><td>Old ASG</td><td>Instant rollback safety net</td></tr>
      <tr><td>13</td><td>Next push deploys back to old slot</td><td>Bidirectional logic in <code>deploy.sh</code></td><td>True Blue&harr;Green cycle</td></tr>
    </tbody>
  </table>
  <p><strong>Why color change alone isn't Blue-Green:</strong> Koi ek hi server par CSS color badal sakta hai. Asli proof alag EC2 instance IDs, alag ASGs, alag Target Groups, aur ALB <code>modify-listener</code> weights ki switching hai!</p>
</div>
""")

    # =========================================================================
    # CHAPTER 9 — GIT AND GITHUB
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 9</div>
  <h1 class="ch-title">Git, GitHub, Commit History &amp; Line Endings</h1>

  <p><strong>Git</strong> distributed version control tool hai jo code history track karta hai; <strong>GitHub</strong> remote cloud hosting hai jahan repo (<code>ROCKSTARAK12/Deploy-Shield</code>) aur GitHub Actions rehte hain. Har commit ka ek unique <strong>SHA</strong> (e.g., <code>c723aa8</code>) hota hai jisse hum exact release artifact trace karte hain.</p>

  <ul>
    <li><code>git status</code> (changed files) · <code>git add</code> (stage) · <code>git commit -m "..."</code> (snapshot) · <code>git push</code> (upload to GitHub) · <code>git pull</code> (download) · <code>git log --oneline</code> (history) · <code>git branch</code> / <code>git checkout</code> (branches) · <code>git archive</code> (export clean tree).</li>
    <li><strong>Actual Commit History (11 Commits on <code>main</code>):</strong> <code>846c745</code> (init) &rarr; <code>3dc4c02</code> (initial monitor app) &rarr; <code>f869561</code> (VPC/SG) &rarr; <code>aebfd21</code> (EC2/ALB/NAT) &rarr; <code>e64d18b</code> (tests/hooks) &rarr; <code>d8f5059</code> (Blue-Green TF) &rarr; <code>d4141d4</code> (ShopShield v1) &rarr; <code>ea42d9a</code> (CI/CD engine + monitoring) &rarr; <code>1f5c7a1</code> (OIDC immutable sub) &rarr; <code>c723aa8</code> (v2.0.0 SAVE10) &rarr; <code>315f076</code> (docs).</li>
    <li><strong>Honest Branching Limitation:</strong> Saare 11 commits seedhe <code>main</code> par kiye gaye—koi <code>feature/*</code> branch + Pull Request workflow abhi use nahi hua.</li>
    <li><strong><code>.gitignore</code> &amp; <code>.gitattributes</code>:</strong> <code>.gitignore</code> <code>node_modules/</code>, <code>.env</code>, <code>*.tfstate</code>, <code>*.tfvars</code>, <code>*.tfplan</code>, aur <code>*.tar.gz</code> ko Git mein jaane se rokta hai (security rule!). <code>.gitattributes</code> <code>*.sh text eol=lf</code> force karta hai kyunki Windows CRLF (<code>\\r\\n</code>) Linux Bash scripts ko <code>$'\r': command not found</code> error dekar tod deta hai!</li>
  </ul>
</div>
""")

    # =========================================================================
    # CHAPTER 10 — CI/CD PIPELINE COMPLETE CODE EXPLANATION
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 10</div>
  <h1 class="ch-title">CI/CD Pipeline Complete Code Walkthrough</h1>

  <p>Hamara CI/CD pipeline <code>.github/workflows/deploy.yml</code> ek <strong>GitHub-hosted Ubuntu runner (<code>ubuntu-latest</code>)</strong> par chalta hai—yeh hamare AWS EC2 instances par nahi, GitHub ke temporary cloud VM par chalta hai aur AWS APIs se OIDC ke through baat karta hai.</p>
""" + code_block("""# .github/workflows/deploy.yml (Key control blocks)
on:
  push:
    branches: [ main ]
    paths: [ 'app/**', 'scripts/**', 'package.json', 'package-lock.json', 'release.json', '.github/workflows/deploy.yml' ]
  workflow_dispatch:
    inputs:
      force_unhealthy: { type: choice, options: ['false', 'true'], default: 'false' }
      simulate_post_switch_failure: { type: choice, options: ['false', 'true'], default: 'false' }

permissions:
  contents: read      # Read repo code only
  id-token: write     # Required to request OIDC JWT from GitHub

concurrency:
  group: deployshield-production-deployment
  cancel-in-progress: false   # Never cancel an active Blue-Green switch mid-flight""") + """
  <h3>What Happens at Each Failure Point?</h3>
  <ul>
    <li><strong>Tests or <code>npm audit</code> fails:</strong> Job stops before AWS OIDC step—AWS touched nahi hota.</li>
    <li><strong>OIDC auth fails:</strong> Pipeline stops before packaging/S3 upload.</li>
    <li><strong>SSM or standby health check fails:</strong> <code>scripts/deploy.sh</code> aborts before calling <code>modify-listener</code> (Scenario 1).</li>
    <li><strong>Public validation fails after switch:</strong> <code>rollback_listener()</code> restores original weights and exits 1 (Scenario 2).</li>
  </ul>

  <div class="box warn">
    <span class="box-title">Manual Approval Status (Honest Rubric Disclosure)</span>
    <p>Current <code>deploy.yml</code> mein <strong>manual approval gate configured nahi hai</strong>—push to <code>main</code> seedhe deploy karta hai. Ise add karne ke liye GitHub Repo Settings &rarr; <strong>Environments</strong> mein <code>production</code> environment banakar <em>Required Reviewers</em> enable karna hota hai aur job mein <code>environment: production</code> add karna hota hai.</p>
  </div>
</div>
""")

    # =========================================================================
    # CHAPTER 11 — AMAZON S3 AND ARTIFACT MANAGEMENT
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 11</div>
  <h1 class="ch-title">Amazon S3 &amp; Immutable Artifact Management</h1>

  <p><strong>Object Storage (S3)</strong> files ko objects (data + key + metadata) ke roop mein buckets mein store karta hai. Hamara bucket <code>deployshield-artifacts-855203299893</code> completely private hai (4 Public Access Block flags ON, <strong>AES-256</strong> server-side encryption, aur <strong>Versioning Enabled</strong>).</p>
  <ul>
    <li><strong>Why S3 instead of laptop deploy?</strong> Laptop se deploy audit-able ya repeatable nahi hota. S3 immutable commit-named bundles (e.g., <code>releases/c723aa8/deployshield-blue-c723aa8-20261213145547.tar.gz</code>) rakhta hai.</li>
    <li><strong>Why NOT pack <code>node_modules</code> in tarball?</strong> Windows/Mac binary modules Linux Amazon Linux 2023 par toot sakte hain aur size bada hota hai (~67 KB vs 40+ MB). Isliye tar mein sirf <code>app/</code>, <code>scripts/</code>, <code>package.json</code>, <code>package-lock.json</code>, <code>release.json</code> jaate hain aur EC2 par <code>npm ci --omit=dev</code> chalta hai.</li>
    <li><strong>S3 Artifacts vs Terraform State:</strong> S3 sirf release tarballs aur <code>latest-blue.json</code> / <code>latest-green.json</code> pointers rakhta hai—Terraform state abhi local <code>infrastructure/terraform.tfstate</code> file mein hai (remote S3 backend nahi).</li>
  </ul>
</div>
""")

    # =========================================================================
    # CHAPTER 12 — AWS SYSTEMS MANAGER (SSM) & IMDSv2
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 12</div>
  <h1 class="ch-title">AWS Systems Manager (SSM) &amp; IMDSv2</h1>

  <p><strong>AWS Systems Manager (SSM)</strong> ek agent-based remote management service hai. Har EC2 instance par <code>amazon-ssm-agent</code> chalta hai jo <code>AmazonSSMManagedInstanceCore</code> IAM role ke saath outbound HTTPS (443) par AWS SSM se connect hota hai—isliye <strong>na SSH port 22 chahiye, na public IP, na .pem keys!</strong></p>
  <ul>
    <li><strong>Run Command (<code>AWS-RunShellScript</code>):</strong> GitHub Actions <code>aws ssm send-command</code> call karke unique <code>CommandId</code> leta hai aur <code>get-command-invocation</code> poll karke har EC2 ka <code>Success</code>/<code>Failed</code> status aur stdout/stderr check karta hai.</li>
    <li><strong>IMDSv2 (Session-Token Metadata):</strong> EC2 apne andar se <code>169.254.169.254</code> par <code>PUT /latest/api/token</code> karke token leta hai, phir <code>instance-id</code> aur <code>availability-zone</code> padhkar <code>/etc/deployshield.env</code> mein likhta hai. Token requirement (<code>http_tokens="required"</code>) SSRF attacks se bachata hai.</li>
    <li><strong>Single-Instance Dry Run:</strong> S3 download &rarr; extract to <code>app-release.new</code> &rarr; <code>npm ci --omit=dev</code> &rarr; atomic folder swap &rarr; IMDSv2 env write &rarr; <code>start_server.sh</code> (clears drop-ins + restarts systemd) &rarr; <code>validate_service.sh</code> (<code>/health</code> 200) &rarr; Node assert on <code>/version</code> (rejects <code>bootstrap</code>).</li>
  </ul>
</div>
""")

    # =========================================================================
    # CHAPTER 13 — TERRAFORM AND INFRASTRUCTURE AS CODE
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 13</div>
  <h1 class="ch-title">Terraform &amp; Infrastructure as Code (IaC)</h1>

  <p><strong>Terraform</strong> HashiCorp HCL language mein poori AWS infra define karta hai. Manual console clicks ke bajay code se infra banana repeatable (<code>idempotent</code>) hota hai aur <code>terraform plan</code> apply se pehle exact changes dikhata hai (jaise <code>3 to add, 0 to change, 0 to destroy</code>).</p>
  <ul>
    <li><strong>Core Commands:</strong> <code>init</code> (download AWS provider ~> 6.0) · <code>fmt</code> (format) · <code>validate</code> (syntax check) · <code>plan</code> (preview) · <code>apply</code> (create/update) · <code>output</code> (read values) · <code>destroy</code> (teardown).</li>
    <li><strong><code>lifecycle { ignore_changes = [default_action] }</code> (in <code>alb.tf</code>):</strong> Iske bina har <code>terraform apply</code> live Blue&harr;Green ALB weights ko wapas default Blue-100 par reset kar dega!</li>
  </ul>

  <table>
    <thead><tr><th>File</th><th>Resources Created</th><th>Purpose &amp; Key Dependencies</th></tr></thead>
    <tbody>
      <tr><td><code>providers.tf</code> / <code>variables.tf</code></td><td>Provider AWS, <code>default_tags</code>, variables</td><td>Locks TF &ge; 1.10, AWS ~> 6.0, region <code>ap-south-1</code>.</td></tr>
      <tr><td><code>network.tf</code> / <code>nat.tf</code></td><td>VPC, 2 public + 2 private subnets, IGW, NAT GW, EIP, RTs</td><td>Multi-AZ network foundation.</td></tr>
      <tr><td><code>security.tf</code></td><td><code>deployshield-alb-sg</code>, <code>deployshield-app-sg</code></td><td>Port 80 public &rarr; Port 3000 app SG &rarr; Port 443 egress.</td></tr>
      <tr><td><code>alb.tf</code> / <code>green.tf</code></td><td>ALB, Blue &amp; Green TGs, HTTP listener, Green ASG</td><td>Weighted Blue-Green routing and Green fleet.</td></tr>
      <tr><td><code>compute.tf</code> / <code>user-data.sh</code></td><td>AMI data, Launch Template (IMDSv2), Blue ASG</td><td>4 instances config, Node 22 + SSM bootstrap.</td></tr>
      <tr><td><code>iam.tf</code> / <code>github-oidc.tf</code></td><td>EC2 role/profile, OIDC provider, GitHub Actions role</td><td>Keyless CI/CD + SSM &amp; S3 access.</td></tr>
      <tr><td><code>cicd.tf</code></td><td>S3 bucket + unused CodeBuild/CodeStar/Pipeline IAM</td><td>Active S3 artifact storage + legacy CodeBuild setup.</td></tr>
      <tr><td><code>monitoring.tf</code></td><td><code>DeployShield-Production</code> dashboard + 2 alarms</td><td>ALB/EC2 telemetry &amp; 5XX/latency thresholds.</td></tr>
      <tr><td><code>outputs.tf</code></td><td>VPC, ALB DNS, TG ARNs, ASGs, OIDC role ARN</td><td>Exposes exact resource identifiers cleanly.</td></tr>
    </tbody>
  </table>
</div>
""")

    # =========================================================================
    # CHAPTER 14 — IAM, OIDC AND PROJECT SECURITY
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 14</div>
  <h1 class="ch-title">IAM, GitHub OIDC &amp; Project Security</h1>
""" + svg_oidc_sequence() + """
  <p><strong>Authentication</strong> matlab "aap kaun hain?" (OIDC JWT verify karna); <strong>Authorization</strong> matlab "aap kya kar sakte hain?" (IAM Permission Policy). Humne GitHub Secrets mein permanent AWS Access Keys store <strong>nahi</strong> kiye—kyunki keys leak ho sakti hain aur evaluation rubric mein hard-coded keys par Criterion 5 max 2 marks par cap ho jaata hai.</p>

  """ + concept_card(
      name="GitHub OIDC with Immutable Subject Claim",
      what="Federated short-lived STS role assumption from GitHub Actions without static AWS keys.",
      analogy="Permanent office master key dene ke bajay reception par ID card dikhakar 1 ghante ka temporary visitor pass lena.",
      why="Zero static AWS credentials in GitHub, scoped strictly to main branch of ROCKSTARAK12/Deploy-Shield.",
      how="GitHub issues signed JWT with audience sts.amazonaws.com and immutable subject repo:ROCKSTARAK12@180742723/Deploy-Shield@1494355546:ref:refs/heads/main; AWS STS validates and returns temporary credentials.",
      where_used="Every automated deployment in .github/workflows/deploy.yml.",
      impl_file="infrastructure/github-oidc.tf",
      configured="aws_iam_openid_connect_provider.github + trust policy on immutable & standard main sub + ssm:resourceTag/Project=deployshield condition.",
      why_cfg="GitHub's use_immutable_subject=true broke standard sub matching in Run 49123970027 until we added the immutable sub ARN.",
      if_removed="GitHub Actions fails with Not authorized to perform sts:AssumeRoleWithWebIdentity.",
      prof_q="Why did you use GitHub OIDC instead of IAM Access Keys, and how is it restricted?",
      eng_ans="OIDC eliminates long-lived credentials by exchanging a short-lived GitHub JWT for temporary AWS STS tokens. Our role trust policy restricts assumption to sts.amazonaws.com and the exact main-branch immutable subject of our repository, and its inline policy scopes S3 writes to releases/* and SSM SendCommand to instances tagged Project=deployshield.",
      follow_q="Are there any security limitations remaining in your IAM or app setup?",
      follow_ans="Yes: describe-level read calls use Resource='*', local setup used IAM user deployshield-devops, and the demo ALB serves HTTP rather than HTTPS/ACM."
  ) + """
</div>
""")

    # =========================================================================
    # CHAPTER 15 — AUTOMATED TESTING AND DEVSECOPS
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 15</div>
  <h1 class="ch-title">Automated Testing (Jest/Supertest) &amp; DevSecOps</h1>

  <p><strong>Unit Testing</strong> ek chhote function ko check karta hai; <strong>Integration Testing</strong> Express routes + JSON + headers saath check karta hai (Supertest bina real port khole in-memory requests bhejta hai). <code>npm ci</code> deterministic install karta hai strictly <code>package-lock.json</code> se (CI ke liye mandatory), jabki <code>npm install</code> lockfile modify kar sakta hai.</p>

  <ul>
    <li><strong>All 11 Tests in <code>app/tests/server.test.js</code> (100% Passing):</strong> (1) <code>/</code> HTTP 200 + ShopShield HTML; (2) <code>/monitor.html</code> HTTP 200; (3) All 4 CSS/JS static assets HTTP 200 + MIME types; (4) <code>/health</code> 200 + <code>no-store</code>; (5) <code>release.healthy=false</code> &rarr; <code>503</code>; (6) <code>FORCE_UNHEALTHY=true</code> &rarr; <code>503</code> fault injection; (7) <code>/version</code> respects <code>DEPLOY_ENV</code> &amp; <code>GIT_COMMIT</code>; (8) Coupon feature flag works on <code>blue</code> for <code>v2.0.0</code>; (9) <code>/api/info</code> metadata; (10) Unknown route &rarr; <code>404</code>; (11) Security headers (<code>nosniff</code>, no <code>x-powered-by</code>, no HSTS, no <code>upgrade-insecure-requests</code>).</li>
    <li><strong>DevSecOps Security Scan:</strong> <code>npm audit --omit=dev --audit-level=high</code> production dependencies (<code>express</code>, <code>helmet</code>, <code>dotenv</code>) check karta hai — result: <strong>0 high/critical vulnerabilities</strong>.</li>
    <li><strong>Deliberate Fault Injection vs Real Build:</strong> <code>FORCE_UNHEALTHY=true</code> sirf runtime environment override hai jo <code>workflow_dispatch</code> se Scenario 1 demo ke liye inject hota hai—ordinary production code aur unit tests healthy hi rehte hain.</li>
  </ul>
</div>
""")
    return "\n".join(parts)
