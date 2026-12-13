from helpers import code_block, hinglish_box, viva_box, warn_box, tip_box, concept_card
from diagrams import svg_architecture, svg_devops_lifecycle, svg_network, svg_native_vs_actual

def build_part1() -> str:
    parts = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    parts.append("""
<div class="cover">
  <div>
    <span class="cover-badge">IT317E DevOps Engineering · Unit 3 · CO3 · UC03</span>
    <h1>DeployShield: Complete AWS DevOps Project &amp; Viva Masterbook</h1>
    <p class="subtitle">Blue-Green CI/CD Pipeline for a Highly Available E-Commerce Web Application (ShopShield) on AWS</p>

    <div class="cover-grid">
      <div class="cover-card"><div class="lbl">Institution</div><div class="val">KIET Group of Institutions</div></div>
      <div class="cover-card"><div class="lbl">Use Case</div><div class="val">UC03 — Blue-Green CI/CD Pipeline (70 Marks)</div></div>
      <div class="cover-card"><div class="lbl">Project &amp; Storefront</div><div class="val">DeployShield (Infra &amp; Monitor) / ShopShield (Store)</div></div>
      <div class="cover-card"><div class="lbl">AWS Region &amp; CLI Profile</div><div class="val">ap-south-1 (Mumbai) · profile: deployshield</div></div>
      <div class="cover-card"><div class="lbl">GitHub Repository</div><div class="val">github.com/ROCKSTARAK12/Deploy-Shield (branch: main)</div></div>
      <div class="cover-card"><div class="lbl">Live ALB Endpoint</div><div class="val">deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</div></div>
    </div>

    <div class="box hinglish">
      <span class="box-title">How to Use This Book Tonight</span>
      <p>Yeh kitab bilkul zero se start karti hai. Aapko AWS ya DevOps pehle se aata ho yeh bilkul zaroori nahi hai. Har concept pehle simple <strong>Hinglish</strong> mein samjhaya gaya hai, phir ek chhota <strong>English answer</strong> diya gaya hai jo aap kal viva mein directly bol sakte hain. Jahan koi rubric gap ya limitation hai (jaise CodeDeploy subscription error ya manual approval missing hona), woh bhi 100% honestly likha gaya hai taaki professor ke cross-questions mein aap bilkul na phansein.</p>
    </div>
  </div>

  <div class="cover-footer">
    <strong>Verified Baseline (2026-12-13):</strong> Production serving ShopShield <code>v2.0.0</code> on Blue ASG (100% ALB weight, commit <code>c723aa8</code>), Green ASG standby (0% ALB weight, healthy), 11/11 Jest tests passing, 0 high/crit prod vulnerabilities, 0/17,970 failed requests measured under 25-VU k6 live transition test, CloudWatch dashboard <code>DeployShield-Production</code> active.
  </div>
</div>
""")

    # =========================================================================
    # TABLE OF CONTENTS
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Navigation Map</div>
  <h1 class="ch-title">Table of Contents</h1>
  <ul class="toc-list">
    <li><strong>Section 0:</strong> Official 70-Mark Evaluation Rubric &amp; UC03 Gap Analysis</li>
    <li><strong>Chapter 1:</strong> Understand My Project in Five Minutes (+ Scripts)</li>
    <li><strong>Chapter 2:</strong> DevOps From Absolute Zero (27 Core Terms)</li>
    <li><strong>Chapter 3:</strong> Website (ShopShield) &amp; Health Dashboard (DeployShield)</li>
    <li><strong>Chapter 4:</strong> AWS, Cloud Fundamentals &amp; Well-Architected Pillars</li>
    <li><strong>Chapter 5:</strong> Complete Network Architecture &amp; Request Dry Run</li>
    <li><strong>Chapter 6:</strong> EC2, Launch Templates, systemd &amp; Auto Scaling</li>
    <li><strong>Chapter 7:</strong> Application Load Balancer (ALB) in Depth</li>
    <li><strong>Chapter 8:</strong> Blue-Green Deployment From Basic to Advanced</li>
    <li><strong>Chapter 9:</strong> Git, GitHub, Commit History &amp; Line Endings</li>
    <li><strong>Chapter 10:</strong> CI/CD Pipeline Complete Code Walkthrough</li>
    <li><strong>Chapter 11:</strong> Amazon S3 &amp; Immutable Artifact Management</li>
    <li><strong>Chapter 12:</strong> AWS Systems Manager (SSM) &amp; IMDSv2</li>
    <li><strong>Chapter 13:</strong> Terraform &amp; Infrastructure as Code</li>
    <li><strong>Chapter 14:</strong> IAM, GitHub OIDC &amp; Project Security</li>
    <li><strong>Chapter 15:</strong> Automated Testing (Jest/Supertest) &amp; DevSecOps</li>
    <li><strong>Chapter 16:</strong> Artificial Load Testing (Grafana k6) — Main Demo</li>
    <li><strong>Chapter 17:</strong> Blue-Green Switching &amp; Rollback Dry Run (5 Scenarios)</li>
    <li><strong>Chapter 18:</strong> CloudWatch, Monitoring, Alarms &amp; Reliability</li>
    <li><strong>Chapter 19:</strong> Original AWS-Native Pipeline vs Our Implementation</li>
    <li><strong>Chapter 20:</strong> Complete Project Codebase &amp; Bash Walkthrough</li>
    <li><strong>Chapter 21:</strong> How We Built This Project From Scratch (Timeline &amp; Bugs)</li>
    <li><strong>Chapter 22:</strong> Exact 10–15 Minute Live Demonstration Script</li>
    <li><strong>Chapter 23:</strong> Professor's 155+ Most Likely Viva Questions</li>
    <li><strong>Chapter 24:</strong> Strict Mock Viva (3 Full Interviews)</li>
    <li><strong>Chapter 25:</strong> Cost Optimization, Pricing Estimate &amp; Cleanup</li>
    <li><strong>Chapter 26:</strong> Honest Limitations &amp; Production Roadmap</li>
    <li><strong>Chapter 27:</strong> Last-Minute Revision Cheat Sheet &amp; Memory Tricks</li>
  </ul>

  <div class="box tip" style="margin-top:14px;">
    <span class="box-title">Quick Study Priority Guide</span>
    <p><strong>If you have 3 Hours:</strong> Read Rubric Section &rarr; Ch 1 &rarr; Ch 3 &rarr; Ch 5 &rarr; Ch 7 &rarr; Ch 8 &rarr; Ch 10 &rarr; Ch 14 &rarr; Ch 16 &rarr; Ch 17 &rarr; Ch 19 &rarr; Ch 22 &rarr; MUST KNOW Qs in Ch 23.<br>
    <strong>If you have 1 Hour:</strong> Read Ch 1, Rubric Gaps, Ch 16 (Load Test), Ch 19 (Why SSM instead of CodeDeploy), Ch 22 (Demo Script), and Ch 27 (Cheat Sheet).<br>
    <strong>Morning 20-Min Revision:</strong> Read only <code>DeployShield_Last_Minute_Revision.pdf</code> and rehearse the 1-minute speech.</p>
  </div>
</div>
""")

    # =========================================================================
    # RUBRIC-MAPPED EVALUATION SECTION (70 MARKS)
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Evaluation Alignment (ESE_UseCases.xlsx)</div>
  <h1 class="ch-title">Official 70-Mark Rubric &amp; UC03 Audit</h1>

  <p>Aapka evaluation <strong>IT317E DevOps Engineering</strong> ke official workbook <code>ESE_UseCases.xlsx</code> (Use Case <strong>UC03</strong>, Unit 3, CO3, total <strong>70 Marks</strong>) par based hai. Professor sirf working website nahi dekh rahe—woh neeche diye gaye 9 criteria aur hard rules (jaise zero hard-coded keys aur post-demo cleanup) check karenge.</p>

  <h2>1. UC03 Official Requirements vs Our Actual Implementation</h2>
  <table>
    <thead>
      <tr><th>UC03 Requirement</th><th>Expected by Syllabus</th><th>Actual Project Status</th><th>Honest Explanation for Viva</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Task 1:</strong> Code in GitHub/CodeCommit + branching</td><td>Git repo with branching strategy</td><td><strong>Partial:</strong> 11 commits in <code>ROCKSTARAK12/Deploy-Shield</code>, all on <code>main</code></td><td>Acknowledge that commits are clean and incremental, but feature-branch PR workflow was skipped for solo speed.</td></tr>
      <tr><td><strong>Task 2:</strong> CodeBuild build, unit test, S3 artifact</td><td>CodeBuild + <code>buildspec.yml</code> &rarr; S3</td><td><strong>Substituted:</strong> GitHub Actions runs <code>npm test</code> &amp; <code>npm audit</code> &rarr; S3</td><td><code>deployshield-build</code> &amp; <code>buildspec.yml</code> exist in repo/TF, but GitHub Actions executes CI cleanly alongside OIDC.</td></tr>
      <tr><td><strong>Task 3:</strong> CodeDeploy Blue-Green on EC2 ASG + ALB</td><td>CodeDeploy + <code>appspec.yml</code></td><td><strong>Substituted:</strong> <code>scripts/deploy.sh</code> + AWS SSM + ALB ModifyListener</td><td>AWS Free account returned <code>SubscriptionRequiredException</code> on CodeDeploy; replaced without paid upgrade.</td></tr>
      <tr><td><strong>Task 4:</strong> Manual approval before production</td><td>Pipeline pauses for human approval</td><td><strong>MISSING (Gap):</strong> Push to <code>main</code> auto-deploys</td><td>Honest gap! Explain how GitHub Environments (<code>production</code> with Required Reviewers) adds this in 2 minutes.</td></tr>
      <tr><td><strong>Task 5:</strong> Demonstrate release &amp; rollback</td><td>Live release + rollback + video</td><td><strong>Verified Live:</strong> Runs <code>49124402578</code>, <code>49124631894</code>, <code>49124822731</code></td><td>Video deliverable must be recorded manually before submission using our recording script in Ch 22 / Demo PDF.</td></tr>
    </tbody>
  </table>
""" + svg_native_vs_actual() + """
  <div class="box warn">
    <span class="box-title">Two Critical Hard-Cap Rules in ESE_UseCases.xlsx</span>
    <ul>
      <li><strong>No-IaC Cap:</strong> Console-only setup without Terraform/CloudFormation caps Criterion 3 at Needs Improvement (0–4/10). <em>Our status: Full Terraform stack (10+ .tf files).</em></li>
      <li><strong>Hard-Coded Secrets Cap:</strong> Any AWS access key committed in Git caps Criterion 5 at <strong>2/8 marks</strong>. <em>Our status: Zero static AWS keys; uses GitHub OIDC.</em></li>
    </ul>
  </div>

  <h2>2. Criterion-by-Criterion Rubric Preparation (All 9 Criteria)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:16%">Criterion &amp; Marks</th>
        <th style="width:20%">Excellent Band Requires</th>
        <th style="width:24%">Our Verified Evidence &amp; Files</th>
        <th style="width:22%">Show in Demo (Console / CLI)</th>
        <th style="width:18%">Gaps / Be Honest About</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>1. Problem &amp; Architecture Design</strong><br>(8 Marks · CO1)<br>Excellent: 7–8</td>
        <td>Complete diagram with AZs, subnets, data flow; design justified against Well-Architected pillars &amp; HA.</td>
        <td>Multi-AZ VPC <code>10.0.0.0/16</code>, 2 public + 2 private subnets, ShopShield + Monitor separation.<br>Files: <code>network.tf</code>, <code>docs/ARCHITECTURE.md</code></td>
        <td>Show VPC &amp; Subnets in AWS Console + Fig 3 network diagram + <code>terraform -chdir=infrastructure output</code></td>
        <td>Single NAT Gateway (cost trade-off); HTTP-only (no ACM TLS cert yet).</td>
      </tr>
      <tr>
        <td><strong>2. AWS Services Implementation</strong><br>(12 Marks · CO1, CO4)<br>Excellent: 11–12</td>
        <td>All mandatory services working end-to-end with correct VPC, SG, subnet setup.</td>
        <td>VPC, EC2 (4x <code>t3.micro</code>), Blue &amp; Green ASGs, ALB, Blue &amp; Green TGs, S3, IAM, SSM, CloudWatch working live.</td>
        <td>EC2 Instances, Target Groups (<code>deployshield-tg</code>, <code>deployshield-green-tg</code>), Listener Weights, S3 bucket.</td>
        <td>CodeDeploy/CodePipeline replaced with GitHub Actions + SSM due to Free plan <code>SubscriptionRequiredException</code>. Faculty approval needed for substitution.</td>
      </tr>
      <tr>
        <td><strong>3. IaC &amp; Automation</strong><br>(10 Marks · CO2)<br>Excellent: 9–10</td>
        <td>Entire stack reproducible from code; modular, parameterised, state management &amp; repeatable create/destroy.</td>
        <td>12 <code>.tf</code> files in <code>infrastructure/</code>, <code>variables.tf</code>, <code>outputs.tf</code>, <code>lifecycle { ignore_changes }</code> on ALB listener.</td>
        <td>Run <code>terraform -chdir=infrastructure validate</code> and walk through <code>compute.tf</code>, <code>alb.tf</code>, <code>green.tf</code>.</td>
        <td>Uses flat files &amp; local <code>terraform.tfstate</code> (not modular folders or S3+DynamoDB remote locking).</td>
      </tr>
      <tr>
        <td><strong>4. CI/CD &amp; Deployment Strategy</strong><br>(10 Marks · CO3)<br>Excellent: 9–10</td>
        <td>Automated pipeline triggered by commit; Blue-Green strategy &amp; rollback demonstrated.</td>
        <td><code>.github/workflows/deploy.yml</code> + <code>scripts/deploy.sh</code>. Runs <code>49123970027</code>, <code>49124402578</code>, <code>49124631894</code>, <code>49124822731</code>.</td>
        <td>Show GitHub Actions run logs, S3 tarballs, and live switch under <code>k6</code> load.</td>
        <td><strong>Manual production approval gate is missing</strong>; <code>buildspec.yml</code>/<code>appspec.yml</code> are retained but inactive.</td>
      </tr>
      <tr>
        <td><strong>5. Security &amp; DevSecOps</strong><br>(8 Marks · CO5)<br>Excellent: 7–8</td>
        <td>Least-privilege IAM, no exposed secrets, encryption at rest/transit, scanning &amp; strict SGs.</td>
        <td>OIDC JWT (no secrets), tagged SSM condition, private EC2s, App SG port 3000 from ALB SG only, IMDSv2, AES-256 S3, <code>npm audit</code> (0 vulns), Helmet.</td>
        <td>Show <code>github-oidc.tf</code>, Security Groups, EC2 IMDSv2 setting, and CI <code>npm audit</code> step.</td>
        <td>HTTP :80 instead of HTTPS :443; some describe APIs use <code>Resource = "*"</code>; local AWS CLI profile used during setup.</td>
      </tr>
      <tr>
        <td><strong>6. Monitoring, Logging &amp; Reliability</strong><br>(7 Marks · CO5)<br>Excellent: 6–7</td>
        <td>CloudWatch logs/metrics captured, dashboards &amp; alarms with notifications, failure simulation &amp; health checks.</td>
        <td>Dashboard <code>DeployShield-Production</code>, 2 alarms (<code>5XX</code>, <code>Latency</code>), <code>/monitor.html</code>, Scenario 1 &amp; 2 failure demos.</td>
        <td>Open CloudWatch Dashboard &amp; Alarms in Console + live <code>/monitor.html</code>.</td>
        <td><strong>SNS email/SMS notifications not attached</strong> to alarms; CloudWatch Agent app logs not shipped; alarms don't trigger rollback directly.</td>
      </tr>
      <tr>
        <td><strong>7. Cost Awareness &amp; Hygiene</strong><br>(3 Marks · CO5)<br>Excellent: 3</td>
        <td>Cost estimate provided, right-sized/Free Tier resources, tagging, and cleanup after demo.</td>
        <td><code>t3.micro</code> instances, <code>default_tags</code> in <code>providers.tf</code>, <code>docs/CLEANUP_GUIDE.md</code>, cost table in Ch 25.</td>
        <td>Show <code>providers.tf</code> tags, Ch 25 cost estimate, and <code>docs/CLEANUP_GUIDE.md</code>.</td>
        <td>4 EC2s + NAT GW + ALB consume credits hourly; cleanup MUST be executed right after demo.</td>
      </tr>
      <tr>
        <td><strong>8. Documentation &amp; Version Control</strong><br>(5 Marks · CO3)<br>Excellent: 5</td>
        <td>Clear README with setup/architecture, meaningful commits, proper branching, readable code.</td>
        <td><code>README.md</code>, 7 <code>docs/*.md</code> files, 11 incremental commits from <code>846c745</code> to <code>315f076</code>.</td>
        <td>Open <code>README.md</code> on GitHub and run <code>git log --oneline</code>.</td>
        <td>All commits directly on <code>main</code> (no feature branch / PR history).</td>
      </tr>
      <tr>
        <td><strong>9. Demonstration &amp; Viva</strong><br>(7 Marks · CO1–CO5)<br>Excellent: 6–7</td>
        <td>Confident live demo, explains trade-offs, answers SAA-C03 conceptual questions &amp; individual contribution.</td>
        <td>Live URL working, <code>k6</code> test script ready, this textbook + Demo PDF + Revision PDF.</td>
        <td>Execute Ch 22 10–15 min script calmly.</td>
        <td>Do not bluff on CodeDeploy or manual approval—explain honestly using Ch 19.</td>
      </tr>
    </tbody>
  </table>
</div>
""")

    # =========================================================================
    # CHAPTER 1 — UNDERSTAND MY PROJECT IN FIVE MINUTES
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 1</div>
  <h1 class="ch-title">Understand My Project in Five Minutes</h1>

  <h2>The Festival Sale Story (Real-Life Analogy)</h2>
  <p>Imagine ek online electronics store hai — <strong>ShopShield</strong>. Diwali sale chal rahi hai aur 500 log ek saath headphones aur keyboards apne cart mein daal kar checkout kar rahe hain. Achanak company ko website mein ek naya discount coupon (<code>SAVE10</code> — 10% off) add karna hai.</p>
  <p><strong>Traditional / Old Method (Dangerous):</strong> Developer live server band karta hai, naya code copy karta hai, `npm install` chalata hai, aur server restart karta hai. Is 2–3 minute mein website crash ya down ho jaati hai. Customers ko error dikhta hai, aur agar naye code mein bug nikla toh wapas purana code laane mein aur 10 minute lagte hain!</p>
  <p><strong>Our DeployShield Method (Blue-Green):</strong> Hum ek nahi, <strong>do identical shops</strong> chalate hain:</p>
  <ul>
    <li><strong>Blue Environment:</strong> Do servers jo abhi live customers ko <code>v1.0.0</code> serve kar rahe hain (100% traffic).</li>
    <li><strong>Green Environment:</strong> Do standby servers jo abhi 0% customer traffic le rahe hain.</li>
  </ul>
  <p>Jab developer naya <code>v2.0.0</code> (<code>SAVE10</code> coupon) GitHub par push karta hai, toh automated pipeline pehle saare tests pass karti hai, phir naya code sirf <strong>standby servers</strong> par install aur check karti hai. Jab standby servers 100% healthy prove ho jaate hain, tab <strong>Application Load Balancer (ALB)</strong> ek second mein traffic switch kar deta hai (100% &rarr; 0% aur 0% &rarr; 100%). Customers ko website down hi nahi milti, unka shopping cart <code>localStorage</code> mein safe rehta hai, aur agar switch ke baad koi error aaye toh pipeline turant traffic wapas purane healthy fleet par mod deti hai (Rollback)!</p>

  <h2>ShopShield vs DeployShield: Clear Distinction</h2>
  <ul>
    <li><strong>ShopShield (<code>/</code>):</strong> Asli customer-facing e-commerce electronics website (search, filter, sort, cart, demo checkout, <code>SAVE10</code> coupon in v2.0.0).</li>
    <li><strong>DeployShield (<code>/monitor.html</code> + AWS Pipeline):</strong> Poora DevOps automation system + technical health dashboard jo dikhata hai ki abhi traffic Blue se aa raha hai ya Green se, kis EC2 instance ID, AZ, aur Git commit se aa raha hai.</li>
  </ul>

  <h2>Why Is This a DevOps Project (Not Just Website Hosting)?</h2>
  <p>Normal hosting mein aap code ek server par daal kar chhod dete hain. Yahan code push karne se lekar testing, security audit, AWS OIDC authentication, S3 artifact packaging, private EC2 servers par zero-SSH deployment, multi-AZ load balancing, synthetic load testing (17,970 requests with 0 failures), automatic rollback, aur CloudWatch monitoring tak sab kuch automated aur Infrastructure-as-Code (Terraform) se bana hai.</p>

  <h2>Ready-to-Speak Introductions</h2>

  """ + viva_box("30-Second Introduction",
    "Good morning Professor. My project is DeployShield, a Blue-Green CI/CD pipeline on AWS for an e-commerce web application called ShopShield. Instead of updating live production servers directly and risking downtime during releases, we maintain two isolated Multi-AZ Auto Scaling fleets—Blue and Green—behind an Application Load Balancer. Every code push triggers automated tests, security audits, keyless OIDC authentication, S3 artifact packaging, SSM deployment to the standby fleet, health validation, and atomic ALB traffic switching with automatic rollback on failure."
  ) + hinglish_box("30-Second Meaning",
    "Mera project DeployShield ek AWS Blue-Green CI/CD pipeline hai jo ShopShield e-commerce website ke liye banaya gaya hai. Live servers par directly update karke downtime laane ke bajay, hum ALB ke peeche do alag fleets (Blue aur Green) rakhte hain. Naya code pehle standby fleet par test aur verify hota hai, phir ALB traffic switch karta hai—aur agar fail ho toh automatic rollback ho jaata hai."
  ) + viva_box("1-Minute Introduction",
    "DeployShield solves the real-world problem of release downtime and risky rollbacks in e-commerce applications. Our application tier runs across two Availability Zones in private subnets behind a public Application Load Balancer in ap-south-1. The infrastructure—including the VPC, NAT Gateway, security groups, two Auto Scaling Groups, weighted target groups, encrypted S3 artifact bucket, GitHub OIDC role, and CloudWatch dashboard—is provisioned with Terraform. When we push to GitHub main, GitHub Actions runs Jest tests and npm audit, assumes a temporary AWS IAM role via OIDC without storing static keys, uploads a commit-versioned archive to S3, deploys to whichever environment currently has zero traffic via AWS SSM Run Command, verifies /health and /version, and switches ALB weights from 100/0 to 0/100. We verified this under a 25-virtual-user k6 load test of 17,970 requests with zero failed requests, and also tested pre-switch 503 rejection and automatic post-switch rollback."
  ) + """

  <h3>2-Minute Technical Summary &amp; 5-Minute Walkthrough Outline</h3>
  <ul>
    <li><strong>2-Minute Technical Pitch:</strong> Add three architectural specifics to the 1-minute script: (1) Why CodeDeploy was replaced (<code>SubscriptionRequiredException</code> on AWS Free account plan) with GitHub Actions + S3 + SSM; (2) How feature flags in <code>release.json</code> decouple business features (<code>SAVE10</code>) from environment colors (Blue/Green) so deploying v2 to Blue keeps <code>SAVE10</code> active; (3) How <code>scripts/deploy.sh</code> preserves <code>ORIGINAL_FORWARD_CONFIG</code> for instant rollback.</li>
    <li><strong>5-Minute Complete Story:</strong> Walk sequentially through: Business Problem &rarr; VPC Private/Public Multi-AZ Topology &rarr; Terraform IaC &rarr; CI/CD OIDC Flow &rarr; Bidirectional Blue-Green Engine &rarr; Live <code>k6</code> Results (17,970 reqs, 0% fail) &rarr; Failure Scenarios 1 &amp; 2 &rarr; CloudWatch &amp; Honest Rubric Gaps (manual approval &amp; SNS notifications).</li>
  </ul>
</div>
""")

    # =========================================================================
    # CHAPTER 2 — DEVOPS FROM ABSOLUTE ZERO
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 2</div>
  <h1 class="ch-title">DevOps From Absolute Zero</h1>
  <p>Har ek basic shabd jo viva mein pucha ja sakta hai, uska simple matlab aur hamare project se direct connection:</p>
""" + svg_devops_lifecycle() + """
  <table>
    <thead><tr><th style="width:18%">Term</th><th style="width:42%">Simple Hinglish Explanation + Formal English</th><th style="width:40%">In DeployShield Project</th></tr></thead>
    <tbody>
      <tr><td><strong>Software Development</strong></td><td>Code likhna aur features banana.<br><em>Writing, designing, and maintaining application source code.</em></td><td>Building ShopShield UI + Express backend (<code>app/server.js</code>).</td></tr>
      <tr><td><strong>Server &amp; Hosting</strong></td><td>Server ek remote computer hai jo 24/7 app chalata hai; hosting matlab us par website live rakhna.<br><em>A compute machine running services accessible over a network.</em></td><td>4 EC2 <code>t3.micro</code> Linux virtual machines running Node.js on port 3000.</td></tr>
      <tr><td><strong>Production Environment</strong></td><td>Asli environment jahan real customers website use karte hain.<br><em>The live environment serving end-user traffic.</em></td><td>Currently Blue ASG (<code>weight = 100</code> on ALB).</td></tr>
      <tr><td><strong>Deployment</strong></td><td>Naye code ko server par pahuncha kar start karna.<br><em>Delivering and activating a tested software version in a target environment.</em></td><td><code>scripts/deploy.sh</code> downloading S3 archive via SSM and restarting <code>systemd</code>.</td></tr>
      <tr><td><strong>Downtime / Uptime</strong></td><td>Downtime matlab jab website band ya error de; Uptime matlab jitna time site smoothly chale.<br><em>Periods when a service is unavailable vs operational.</em></td><td>Measured via <code>/health</code> checks &amp; <code>k6</code> (0% failed requests during v1&rarr;v2 switch).</td></tr>
      <tr><td><strong>High Availability (HA)</strong></td><td>Agar ek server ya data center (AZ) band ho jaye toh bhi site chalti rahe.<br><em>System ability to stay operational despite component or AZ failures.</em></td><td>2 EC2 instances per ASG across 2 AZs (<code>ap-south-1a</code> &amp; <code>1b</code>).</td></tr>
      <tr><td><strong>Scalability</strong></td><td>Traffic badhne par aur capacity add karne ki capability.<br><em>Ability to handle growing workload by adding resources (horizontal) or upgrading size (vertical).</em></td><td>ASGs have <code>min=2, max=4</code> (note: dynamic CPU scaling policy is not configured).</td></tr>
      <tr><td><strong>Fault Tolerance &amp; Reliability</strong></td><td>Ek hissa fail hone par system ka crash na hona aur consistently sahi output dena.<br><em>Continuing operation despite faults; performing expected functions consistently.</em></td><td>If 1 Blue EC2 dies, ALB routes 100% traffic to the 2nd Blue EC2; ASG replaces dead VM.</td></tr>
      <tr><td><strong>Latency &amp; Throughput</strong></td><td>Latency = ek request ka response time (ms); Throughput = har second kitni requests handle huin (req/s).</td><td>In <code>k6</code> 25-VU test: avg latency <code>32.22 ms</code>, p95 <code>40.94 ms</code>, throughput <code>187.94 req/s</code>.</td></tr>
      <tr><td><strong>DevOps &amp; Automation</strong></td><td>Dev + Ops teams + tools ka combo jo manual clicks hatakar fast &amp; safe releases karta hai.<br><em>Combining software engineering and operations with automated tooling.</em></td><td>Terraform + GitHub Actions + OIDC + S3 + SSM + ALB.</td></tr>
      <tr><td><strong>CI (Continuous Integration)</strong></td><td>Har code push par automatic install, unit tests, aur security scan chalna.<br><em>Automatically building and testing every code change in a shared repo.</em></td><td><code>npm ci</code> + <code>npm test</code> (11 Jest tests) + <code>npm audit</code> on every push to <code>main</code>.</td></tr>
      <tr><td><strong>CD: Delivery vs Deployment</strong></td><td>Delivery mein human approval ke baad prod jaata hai; Deployment mein pass hote hi auto prod jaata hai.<br><em>Delivery pauses for manual approval; Deployment releases automatically after tests pass.</em></td><td>Our workflow does Continuous Deployment (no manual approval gate yet — documented gap).</td></tr>
      <tr><td><strong>Pipeline &amp; Stage</strong></td><td>Pipeline ek automated assembly line hai; Stage uska ek step (Test, Build, Deploy).<br><em>An automated workflow composed of sequential/parallel stages.</em></td><td><code>.github/workflows/deploy.yml</code> job steps.</td></tr>
      <tr><td><strong>Artifact, Release, Versioning</strong></td><td>Artifact = pack kiya hua deployable zip/tar file; Versioning = <code>1.0.0</code> &rarr; <code>2.0.0</code>; Release = ek verified version jo users ko diya jaye.</td><td>Commit-tagged <code>.tar.gz</code> in S3 (e.g., <code>deployshield-blue-c723aa8-*.tar.gz</code>) + <code>release.json</code>.</td></tr>
      <tr><td><strong>Health Check &amp; Rollback</strong></td><td>Health check = puchna "theek ho?"; Rollback = naya version fail hone par turant purane healthy version par lautna.</td><td><code>GET /health</code> (200 vs 503) &amp; <code>rollback_listener()</code> restoring ALB weights.</td></tr>
    </tbody>
  </table>
</div>
""")

    # =========================================================================
    # CHAPTER 3 — UNDERSTAND THE WEBSITE AND HEALTH DASHBOARD
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 3</div>
  <h1 class="ch-title">Understanding ShopShield &amp; DeployShield Dashboard</h1>

  <h2>1. How All Seven Components Connect Together</h2>
  <ol>
    <li><strong>ShopShield (<code>app/public/index.html</code>, <code>store.css</code>, <code>store.js</code>):</strong> Customer-facing electronics store (6 products, search, category filter, price sort, bag, <code>SAVE10</code> coupon in v2, simulated checkout).</li>
    <li><strong>DeployShield Monitor (<code>app/public/monitor.html</code>, <code>style.css</code>, <code>script.js</code>):</strong> Separate DevOps telemetry page showing live environment slot, version, instance ID, AZ, commit, uptime, and measured response time.</li>
    <li><strong>Node.js + Express Backend (<code>app/server.js</code>):</strong> Port <code>3000</code> par dono pages serve karta hai plus JSON APIs (<code>/health</code>, <code>/version</code>, <code>/api/info</code>).</li>
    <li><strong>Blue &amp; Green Environments:</strong> Do alag EC2 fleets jo isi Node.js app ki copies chalate hain, sirf <code>DEPLOY_ENV</code> env var alag hota hai (<code>blue</code> vs <code>green</code>).</li>
    <li><strong>ALB:</strong> Port <code>80</code> par customer request lekar active Target Group ke port <code>3000</code> par bhejta hai.</li>
    <li><strong>CloudWatch:</strong> AWS level par ALB request count, latency, 5XX errors, aur EC2 CPU track karta hai.</li>
    <li><strong>Grafana k6:</strong> Bahar se synthetic HTTP requests bhej kar load aur release cutover check karta hai.</li>
  </ol>

  <h2>2. Web Tech Stack Basics (Beginner Guide)</h2>
  <ul>
    <li><strong>HTML / CSS / JavaScript:</strong> HTML page ka structure banata hai, CSS design/colors/responsive layout deta hai, aur browser JS buttons, search, cart aur API calls chalata hai.</li>
    <li><strong>Node.js &amp; Express.js:</strong> Node.js server par JavaScript chalata hai; Express ek web framework hai jo routes (<code>/health</code>, <code>/version</code>) aur static files serve karta hai.</li>
    <li><strong>npm, <code>package.json</code>, <code>package-lock.json</code>:</strong> npm package manager hai. <code>package.json</code> libraries list karta hai (<code>express ^5.3.0</code>, <code>helmet ^9.0.0</code>, <code>dotenv ^18.0.10</code>); <code>package-lock.json</code> exact versions lock karta hai taaki CI aur EC2 par same code chale.</li>
    <li><strong>REST API, JSON &amp; HTTP Status Codes:</strong> Client HTTP GET request bhejta hai, backend JSON data aur status code lautata hai: <code>200 OK</code> (success), <code>404 Not Found</code> (galat URL), <code>500 Internal Server Error</code> (code crash), <code>503 Service Unavailable</code> (health check fail / overload).</li>
    <li><strong>Environment Variables &amp; <code>localStorage</code>:</strong> Env vars (<code>DEPLOY_ENV</code>, <code>GIT_COMMIT</code>, <code>INSTANCE_ID</code>, <code>AWS_AZ</code>) server ke bahar <code>/etc/deployshield.env</code> mein rakhe jaate hain. <code>localStorage</code> browser ki memory hai jo origin same rehne par reload aur Blue&harr;Green switch ke baad bhi cart save rakhti hai.</li>
  </ul>

  <div class="box warn">
    <span class="box-title">Database &amp; Cart Persistence Reality Check</span>
    <p>ShopShield mein <strong>koi database (RDS/DynamoDB) nahi hai</strong> — product list static hai aur checkout purely simulated hai (demo order ID <code>SS-...</code> generate hota hai, koi real payment collect nahi hota). Cart browser ke <code>localStorage</code> mein store hota hai. Kyunki Blue aur Green dono ek hi ALB URL (same HTTP origin) ke peeche hain, traffic switch hone par browser ka <code>localStorage</code> intact rehta hai. <strong>Limitation:</strong> Agar customer doosre phone/browser se login kare ya incognito band kare, toh cart sync nahi hoga (real company mein Redis/DynamoDB use hota hai).</p>
  </div>

  <h2>3. Backend APIs Explained (Exact Source Code &amp; Behavior)</h2>
""" + code_block("""// app/server.js — Key helper functions & endpoints
function getDeploymentEnv() {
    return process.env.DEPLOY_ENV || release.release || "blue";
}
function isHealthy() {
    if (process.env.FORCE_UNHEALTHY === "true") return false;
    return Boolean(release.healthy);
}

app.get("/health", (req, res) => {
    const healthy = isHealthy();
    res.set("Cache-Control", "no-store");
    res.status(healthy ? 200 : 503).json({
        status: healthy ? "healthy" : "unhealthy",
        version: release.version,
        release: getDeploymentEnv(),
        timestamp: new Date().toISOString()
    });
});

app.get("/version", (req, res) => {
    res.set("Cache-Control", "no-store");
    res.json({
        version: release.version,
        release: getDeploymentEnv(),
        commit: process.env.GIT_COMMIT || "local",
        features: getFeatures()
    });
});""") + """
  <table>
    <thead><tr><th>Endpoint</th><th>Who Calls It?</th><th>Example Response / Meaning</th><th>If It Fails</th></tr></thead>
    <tbody>
      <tr><td><code>GET /</code></td><td>Customer browser, <code>k6</code>, Jest</td><td>Serves <code>index.html</code> (ShopShield storefront, HTTP 200).</td><td>Users cannot open store; post-switch check triggers rollback.</td></tr>
      <tr><td><code>GET /health</code></td><td>ALB Target Group (every 15–30s), <code>validate_service.sh</code>, <code>monitor.html</code>, <code>k6</code></td><td><code>{"status":"healthy","version":"2.0.0","release":"blue","timestamp":"..."}</code> (200 or 503).</td><td>ALB stops sending traffic after 2 failed checks; CI rejects deployment pre-switch.</td></tr>
      <tr><td><code>GET /version</code></td><td><code>store.js</code> (every 5s), <code>deploy.sh</code>, <code>k6</code></td><td>Returns <code>version</code>, <code>release</code> (env), <code>commit</code>, <code>features.coupon</code>.</td><td><code>store.js</code> shows "Release status unavailable"; <code>deploy.sh</code> aborts/rolls back.</td></tr>
      <tr><td><code>GET /api/info</code></td><td><code>monitor.html</code> (<code>script.js</code> every 5s)</td><td>Returns <code>instance</code> (IMDSv2 ID), <code>region</code>, <code>availabilityZone</code>, <code>uptime</code>, <code>strategy</code>, <code>features</code>.</td><td>Monitor dashboard fails to refresh instance telemetry.</td></tr>
      <tr><td><code>GET /monitor.html</code></td><td>Developer / Professor / Examiner</td><td>Serves monitoring dashboard HTML/CSS/JS (HTTP 200).</td><td>Only telemetry page unavailable; storefront unaffected.</td></tr>
    </tbody>
  </table>

  <h2>4. Four-Layer Monitoring Comparison (Crucial Distinction!)</h2>
  <table>
    <thead><tr><th>Layer</th><th>Tool</th><th>What It Checks</th><th>Can It Switch Traffic?</th></tr></thead>
    <tbody>
      <tr><td><strong>Browser Monitor</strong></td><td><code>/monitor.html</code></td><td>Polls <code>/api/info</code> &amp; <code>/health</code> every 5s from user browser; counts observed Blue/Green responses.</td><td><strong>NO!</strong> Read-only observer only.</td></tr>
      <tr><td><strong>ALB Health Checks</strong></td><td>AWS ALB Target Groups</td><td>Hits <code>/health</code> on port <code>3000</code> across all registered EC2s.</td><td>Removes unhealthy EC2 inside a TG; does NOT switch Blue&harr;Green.</td></tr>
      <tr><td><strong>Pipeline Validation</strong></td><td><code>scripts/deploy.sh</code></td><td>Checks localhost + ALB TargetHealth + public <code>/version</code> during deployment.</td><td><strong>YES!</strong> Calls <code>modify-listener</code> &amp; triggers rollback.</td></tr>
      <tr><td><strong>Infra Monitoring</strong></td><td>AWS CloudWatch</td><td>Tracks ALB <code>RequestCount</code>, <code>TargetResponseTime</code>, <code>5XX</code>, <code>HealthyHostCount</code>, EC2 CPU.</td><td><strong>NO!</strong> Alarms monitor only (no SNS/Lambda rollback wired).</td></tr>
    </tbody>
  </table>

  """ + hinglish_box("Why Instance ID Changes & Why Browser Samples != ALB Weights",
    "1) Ek environment mein 2 EC2 instances hain (e.g., <code>i-062392374c2700b3f</code> aur <code>i-0a80829e3645f8475</code>), isliye har 5 second ki polling par ALB round-robin karke doosra instance ID dikha sakta hai bhale hi version same ho.<br>2) Browser-observed sample count sirf yeh batata hai ki aapke browser tab ne kitni baar Blue ya Green se reply dekha—ALB ke actual weights (<code>100</code> vs <code>0</code>) se woh alag ho sakta hai jab cutover ke dauran purana connection reuse ho. Isliye <code>monitor.html</code> par explicitly likha hai: <em>'Browser-observed samples (not ALB configured weights)'</em>."
  ) + """

  <h2>5. How We Fixed the Unstyled HTML Issue (Helmet CSP)</h2>
  <p>Shuru mein jab ShopShield HTTP ALB par khola gaya, HTML bina CSS/JS ke dikh sakta tha kyunki <code>helmet</code> default mein <code>Content-Security-Policy: upgrade-insecure-requests</code> aur HSTS header bhejta hai. Browser un headers ko dekhkar <code>http://.../store.css</code> ko automatically <code>https://.../store.css</code> par upgrade karne ki koshish karta hai, aur kyunki hamare ALB par port 443/HTTPS nahi hai, CSS/JS fail ho jaata hai.</p>
""" + code_block("""// app/server.js — Safe HTTP demo configuration
app.use(helmet({
    contentSecurityPolicy: { directives: { upgradeInsecureRequests: null } },
    strictTransportSecurity: false
}));""") + """
  <p>Isse <code>X-Content-Type-Options: nosniff</code> aur baaki security headers active rahe aur CSS/JS HTTP 200 ke saath cleanly load huye. (Production mein ACM SSL certificate lagakar HTTPS enable karna zaroori hota hai.)</p>

  <div class="two-col">
    <div class="shot">
      <img src="../assets/shopshield-live-v2.png" alt="Live ShopShield v2.0.0 Storefront">
      <div class="svg-cap">Live ShopShield v2.0.0 showing SAVE10 demo order SS-MXLZKG3A (₹4,049).</div>
    </div>
    <div class="shot">
      <img src="../assets/monitor-live-v2.png" alt="Live DeployShield Monitor v2.0.0">
      <div class="svg-cap">Live /monitor.html showing v2.0.0 on BLUE (i-062392374c2700b3f, 30 ms).</div>
    </div>
  </div>
</div>
""")

    # =========================================================================
    # CHAPTER 4 — AWS AND CLOUD COMPUTING FUNDAMENTALS
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 4</div>
  <h1 class="ch-title">AWS, Cloud Fundamentals &amp; Well-Architected Pillars</h1>

  <p><strong>Cloud Computing</strong> matlab internet par compute, storage aur networking rent par lena (pay-as-you-go), khud physical server khareedne ke bajay. <strong>AWS Account (<code>855203299893</code>)</strong> hamara isolated cloud environment hai. <strong>AWS Region (<code>ap-south-1</code> — Mumbai)</strong> ek geographical area hai jisme multiple independent data-center clusters hote hain jinhe <strong>Availability Zones (<code>ap-south-1a</code>, <code>ap-south-1b</code>)</strong> kehte hain. Humne <code>ap-south-1</code> chuna kyunki India ke users aur hamare k6 test ke liye lowest latency (~26–36 ms) milti hai.</p>

  <ul>
    <li><strong>AWS Console vs AWS CLI:</strong> Console browser GUI hai; CLI (<code>aws --profile deployshield</code>) terminal automation tool hai jise <code>scripts/deploy.sh</code> aur hum verify karne ke liye use karte hain.</li>
    <li><strong>ARN (Amazon Resource Name):</strong> Har AWS resource ka unique address (e.g., <code>arn:aws:iam::855203299893:role/deployshield-github-actions-role</code>).</li>
    <li><strong>Resource Tags:</strong> Key-value labels (<code>Project=deployshield</code>, <code>Environment=production</code>, <code>ManagedBy=Terraform</code>) jo cost tracking aur IAM security conditions (<code>ssm:resourceTag/Project</code>) ke kaam aate hain.</li>
    <li><strong>Shared Responsibility Model:</strong> AWS hardware, physical data centers, aur hypervisor secure karta hai ("Security OF the Cloud"); hum VPC, SGs, IAM, OS patches, aur Node.js code secure karte hain ("Security IN the Cloud").</li>
    <li><strong>AWS Free Account Plan &amp; Promotional Credits:</strong> Hamara account Free plan par hai jahan promotional credits se EC2/ALB/NAT chal rahe hain, lekin CodeDeploy jaise kuch services <code>SubscriptionRequiredException</code> dete hain.</li>
  </ul>

  <h2>AWS Well-Architected Framework Mapping (Honest Assessment)</h2>
  <table>
    <thead><tr><th>Pillar</th><th>Strong in DeployShield</th><th>Honest College-Demo Limitation</th></tr></thead>
    <tbody>
      <tr><td><strong>1. Operational Excellence</strong></td><td>Full Terraform IaC, GitHub Actions CI/CD, SSM automation, rollback validation.</td><td>No automated SNS alerts or manual approval gate yet.</td></tr>
      <tr><td><strong>2. Security</strong></td><td>Private EC2s, no SSH, OIDC keyless auth, IMDSv2, encrypted S3 &amp; EBS, <code>npm audit</code>, Helmet.</td><td>HTTP :80 only (no TLS/ACM), local Terraform state, some <code>Resource="*"</code> read permissions.</td></tr>
      <tr><td><strong>3. Reliability</strong></td><td>Multi-AZ ALB + Blue/Green ASGs (4 instances), health checks, pre-switch 503 block &amp; post-switch rollback.</td><td>Single NAT Gateway (AZ-1 SPOF for outbound traffic); no dynamic scaling policies; ASG replacement boots <code>bootstrap.js</code>.</td></tr>
      <tr><td><strong>4. Performance Efficiency</strong></td><td>Measured avg <code>32.22 ms</code>, p95 <code>40.94 ms</code> under 25 VUs; ALB distributes across 2 AZs.</td><td>Static <code>t3.micro</code> instances without CloudFront CDN or caching layer.</td></tr>
      <tr><td><strong>5. Cost Optimization</strong></td><td>Uses small <code>t3.micro</code> instances, avoids RDS/CodeDeploy charges, full cleanup guide ready.</td><td>Blue-Green keeps 4 EC2s + NAT GW + ALB running 24/7 during demo window.</td></tr>
      <tr><td><strong>6. Sustainability</strong></td><td>Right-sized <code>t3.micro</code>, clean post-demo teardown plan so idle compute is eliminated.</td><td>Standby fleet remains running idle until destroyed after viva.</td></tr>
    </tbody>
  </table>
</div>
""")

    # =========================================================================
    # CHAPTER 5 — COMPLETE NETWORK ARCHITECTURE
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 5</div>
  <h1 class="ch-title">Complete Network Architecture &amp; Request Dry Run</h1>
""" + svg_network() + """
  <h2>Networking Terms From Scratch</h2>
  <ul>
    <li><strong>IP Address &amp; CIDR:</strong> Har machine ka network address. Private IP (<code>10.0.11.38</code>) sirf VPC ke andar chalti hai; Public IP internet par reachable hoti hai. <code>10.0.0.0/16</code> ek CIDR range hai jisme 65,536 IPs aati hain; har subnet <code>/24</code> (256 IPs) ka hai.</li>
    <li><strong>Port &amp; Protocol:</strong> Protocol (HTTP/HTTPS over TCP) batata hai baat kaise hogi; Port gate number hai. Customer <strong>Port 80</strong> (HTTP) par ALB ko hit karta hai, aur Express app EC2 par <strong>Port 3000</strong> par sunta hai.</li>
    <li><strong>DNS:</strong> Domain name (<code>deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</code>) ko IP address mein convert karta hai.</li>
    <li><strong>VPC, Subnets &amp; Route Tables:</strong> VPC aapka private AWS network hai. Public subnets ka route table <code>0.0.0.0/0 &rarr; IGW</code> bhejta hai (ALB ke liye). Private subnets ka route table <code>0.0.0.0/0 &rarr; NAT Gateway</code> bhejta hai (EC2 outbound ke liye).</li>
    <li><strong>IGW vs NAT Gateway + Elastic IP:</strong> IGW internet aur public subnet ke beech two-way gate hai. NAT Gateway (with static Elastic IP) sirf private EC2 ko <em>outbound</em> internet deta hai taaki <code>npm ci</code>, S3 download aur SSM agent chalein—bahar se koi EC2 par connect nahi kar sakta!</li>
    <li><strong>Security Group vs Network ACL:</strong> Security Group instance-level <em>stateful</em> firewall hai (hamne <code>alb-sg</code> aur <code>app-sg</code> use kiye). NACL subnet-level <em>stateless</em> firewall hota hai (default allow-all rakha gaya).</li>
  </ul>

  """ + concept_card(
      name="Private Subnets + NAT Gateway + Security Group Chaining",
      what="EC2 instances placed in subnets with no IGW route and no public IP, reaching internet only via NAT Gateway, accepting inbound TCP 3000 solely from ALB SG.",
      analogy="Bank ke vault room ki tarah: customers sirf front reception counter (ALB in Public Subnet) par aate hain; backend staff (EC2 in Private Subnet) peeche ke one-way service gate (NAT) se saman (npm/S3) mangwate hain.",
      why="Direct internet attacks aur port-22 SSH brute force ko completely block karne ke liye.",
      how="<code>aws_subnet.private</code> has <code>map_public_ip_on_launch = false</code> and routes <code>0.0.0.0/0</code> to <code>nat-0a8cf87eb3e9e8f2f</code>. <code>deployshield-app-sg</code> accepts ingress 3000 only from <code>referenced_security_group_id = aws_security_group.alb.id</code>.",
      where_used="All 4 Blue and Green EC2 instances in ap-south-1a and ap-south-1b.",
      impl_file="infrastructure/network.tf, infrastructure/nat.tf, infrastructure/security.tf",
      configured="VPC 10.0.0.0/16; public 10.0.1.0/24 & 10.0.2.0/24; private 10.0.11.0/24 & 10.0.12.0/24; SG ingress 3000 from ALB SG, egress 443.",
      why_cfg="Enforces defense-in-depth while allowing SSM Agent & npm ci to work.",
      if_removed="Without NAT Gateway, SSM Agent goes offline and npm ci fails; without Private Subnets, EC2s become exposed.",
      prof_q="Why are EC2 instances in private subnets, and does customer traffic pass through the NAT Gateway?",
      eng_ans="EC2 instances sit in private subnets without public IPs to eliminate direct internet exposure and SSH attack surfaces. Customer traffic never touches the NAT Gateway—it flows through the Internet Gateway to the public ALB and directly to EC2 over internal VPC routing. The NAT Gateway is used solely for outbound HTTPS calls to AWS SSM, S3, and the npm registry.",
      follow_q="What happens if the NAT Gateway fails or one Availability Zone fails?",
      follow_ans="Since we have a single NAT Gateway in ap-south-1a, outbound EC2 traffic (SSM/S3/npm) would fail if AZ-1a went down, though existing ALB-to-EC2 customer traffic in AZ-1b would continue! Production systems deploy one NAT Gateway per AZ."
  ) + """

  <h2>End-to-End Customer Request Dry Run</h2>
  <ol>
    <li>Browser resolves <code>deployshield-alb-603261641.ap-south-1.elb.amazonaws.com</code> via DNS to ALB public IPs.</li>
    <li>TCP/HTTP request hits <strong>IGW</strong> &rarr; Public Subnet &rarr; <strong>ALB</strong> (checked by <code>deployshield-alb-sg</code> allowing TCP 80).</li>
    <li>ALB HTTP Listener checks weights: <strong>Blue = 100</strong>, Green = 0 &rarr; picks one healthy Blue EC2 (say <code>10.0.11.38</code> in <code>ap-south-1a</code>).</li>
    <li>Packet crosses VPC internal network to <code>private-1</code> subnet; <code>deployshield-app-sg</code> allows TCP 3000 because source is <code>alb-sg</code>.</li>
    <li>Express app serves <code>index.html</code> (and subsequent requests fetch <code>/store.css</code>, <code>/store.js</code>, <code>/version</code>).</li>
    <li>Response returns to ALB &rarr; IGW &rarr; Customer browser (usually in ~26–36 ms).</li>
  </ol>
</div>
""")

    # =========================================================================
    # CHAPTER 6 — EC2, LAUNCH TEMPLATES AND AUTO SCALING
    # =========================================================================
    parts.append("""
<div class="chapter">
  <div class="chapter-tag">Chapter 6</div>
  <h1 class="ch-title">EC2, Launch Templates, systemd &amp; Auto Scaling</h1>

  <ul>
    <li><strong>EC2 &amp; AMI:</strong> Elastic Compute Cloud virtual machines running latest <strong>Amazon Linux 2023 AMI</strong> fetched via SSM parameter <code>/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64</code>.</li>
    <li><strong><code>t3.micro</code> &amp; EBS:</strong> 2 vCPU burstable, 1 GB RAM instance type—economical for demo credits; 8 GB encrypted <code>gp3</code> EBS root disk.</li>
    <li><strong>Launch Template (<code>lt-0f1e0499fee860969</code>):</strong> Blueprint defining AMI, instance type, IAM instance profile (<code>deployshield-ec2-profile</code>), no public IP, <code>app-sg</code>, IMDSv2 required, encrypted EBS, and <code>user-data.sh</code>.</li>
    <li><strong><code>user-data.sh</code> &amp; <code>cloud-init</code>:</strong> First-boot script installing Node.js 22, enabling <code>amazon-ssm-agent</code>, and starting <code>bootstrap.js</code> on port 3000 (plus legacy <code>codedeploy-agent</code> from earlier design).</li>
    <li><strong><code>systemd</code> (<code>/etc/systemd/system/deployshield.service</code>):</strong> Linux service manager keeping <code>node /opt/deployshield/app-release/app/server.js</code> running 24/7 with <code>Restart=always</code> and loading <code>EnvironmentFile=-/etc/deployshield.env</code>.</li>
  </ul>

  <h2>Blue &amp; Green Auto Scaling Groups (Why 4 Instances?)</h2>
  <table>
    <thead><tr><th>ASG Name</th><th>Capacity</th><th>Subnets / AZs</th><th>Health Check Type</th><th>Target Group</th></tr></thead>
    <tbody>
      <tr><td><code>deployshield-blue-asg</code></td><td>Min 2 · Desired 2 · Max 4</td><td>Private 1 &amp; 2 (<code>1a</code>, <code>1b</code>)</td><td><code>ELB</code> (grace 600s)</td><td><code>deployshield-tg</code></td></tr>
      <tr><td><code>deployshield-green-asg</code></td><td>Min 2 · Desired 2 · Max 4</td><td>Private 1 &amp; 2 (<code>1a</code>, <code>1b</code>)</td><td><code>EC2</code> (grace 600s)</td><td><code>deployshield-green-tg</code></td></tr>
    </tbody>
  </table>

  <div class="box warn">
    <span class="box-title">Two Critical Viva Honesty Facts About ASGs</span>
    <p><strong>1. Static Desired Capacity vs Load Scaling:</strong> Although <code>max_size = 4</code> is set in Terraform, <strong>no dynamic CPU/request target-tracking scaling policy is configured</strong>. Both ASGs maintain <code>desired_capacity = 2</code> for Multi-AZ High Availability and auto-healing (replacing terminated EC2s).<br>
    <strong>2. Instance Replacement Limitation:</strong> If an EC2 instance is terminated and replaced by the ASG, <code>user-data.sh</code> currently starts <code>bootstrap.js</code> (<code>release: "bootstrap"</code>), NOT the latest ShopShield release from S3. Even though <code>deploy.sh</code> writes <code>s3://.../releases/latest-&lt;env&gt;.json</code>, auto-restoring that S3 pointer inside <code>user-data.sh</code> was left as a documented future improvement to avoid risky Launch Template replacement before demo.</p>
  </div>

  """ + viva_box("Why 4 EC2 Instances and 2 ASGs?",
    "We maintain two separate Auto Scaling Groups—Blue and Green—each running 2 t3.micro instances across ap-south-1a and ap-south-1b, giving 4 instances total. Two instances per environment provide Multi-AZ high availability, while keeping Blue and Green in separate ASGs lets us deploy and validate new versions on the standby fleet without ever disturbing the active production fleet."
  ) + """
</div>
""")
    return "\n".join(parts)
