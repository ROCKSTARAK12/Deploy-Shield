"""Crisp vector SVG diagrams for DeployShield PDF books."""

def svg_architecture():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 340" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
    </marker>
  </defs>

  <rect x="8" y="8" width="804" height="324" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="20" y="30" font-size="13" font-weight="700" fill="#0f172a">DeployShield Actual End-to-End Architecture (ap-south-1)</text>

  <!-- CI/CD Lane -->
  <rect x="20" y="45" width="780" height="82" rx="6" fill="#eff6ff" stroke="#bfdbfe"/>
  <text x="30" y="62" font-size="10" font-weight="700" fill="#1d4ed8">CI/CD CONTROL PLANE (GitHub Actions + OIDC)</text>

  <rect x="35" y="72" width="120" height="44" rx="5" fill="#fff" stroke="#1d4ed8"/>
  <text x="95" y="91" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">GitHub (main)</text>
  <text x="95" y="106" font-size="8.5" text-anchor="middle" fill="#475569">Push / Dispatch</text>

  <line x1="155" y1="94" x2="185" y2="94" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="188" y="72" width="150" height="44" rx="5" fill="#fff" stroke="#1d4ed8"/>
  <text x="263" y="91" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">GitHub Actions</text>
  <text x="263" y="106" font-size="8.5" text-anchor="middle" fill="#475569">Jest (11) + npm audit</text>

  <line x1="338" y1="94" x2="368" y2="94" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="371" y="72" width="135" height="44" rx="5" fill="#fff" stroke="#1d4ed8"/>
  <text x="438" y="91" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">GitHub OIDC + STS</text>
  <text x="438" y="106" font-size="8.5" text-anchor="middle" fill="#475569">Immutable Sub Role</text>

  <line x1="506" y1="94" x2="536" y2="94" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="539" y="72" width="120" height="44" rx="5" fill="#fff" stroke="#0284c7"/>
  <text x="599" y="91" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">Amazon S3</text>
  <text x="599" y="106" font-size="8.5" text-anchor="middle" fill="#475569">Encrypted Releases</text>

  <line x1="659" y1="94" x2="689" y2="94" stroke="#334155" stroke-width="1.6" marker-end="url(#arr)"/>

  <rect x="692" y="72" width="96" height="44" rx="5" fill="#fff" stroke="#0284c7"/>
  <text x="740" y="91" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">AWS SSM</text>
  <text x="740" y="106" font-size="8.5" text-anchor="middle" fill="#475569">Run Command</text>

  <!-- Customer & AWS Runtime Lane -->
  <rect x="20" y="142" width="780" height="178" rx="6" fill="#ffffff" stroke="#cbd5e1"/>
  <text x="30" y="160" font-size="10" font-weight="700" fill="#0f172a">AWS RUNTIME VPC (10.0.0.0/16 · Multi-AZ ap-south-1a &amp; ap-south-1b)</text>

  <!-- User / k6 -->
  <rect x="35" y="195" width="110" height="58" rx="5" fill="#f1f5f9" stroke="#475569"/>
  <text x="90" y="218" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">Shoppers / k6</text>
  <text x="90" y="233" font-size="8.5" text-anchor="middle" fill="#475569">HTTP :80</text>
  <text x="90" y="245" font-size="8" text-anchor="middle" fill="#64748b">Browser + Load Test</text>

  <line x1="145" y1="224" x2="188" y2="224" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrBlue)"/>

  <!-- ALB -->
  <rect x="191" y="183" width="145" height="82" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="263" y="206" font-size="10.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">Application LB</text>
  <text x="263" y="222" font-size="8.5" text-anchor="middle" fill="#0f172a">deployshield-alb</text>
  <text x="263" y="237" font-size="8.5" text-anchor="middle" fill="#475569">Listener Port 80</text>
  <text x="263" y="252" font-size="8" text-anchor="middle" fill="#059669">Weighted Forward</text>

  <!-- Blue TG & ASG -->
  <line x1="336" y1="204" x2="395" y2="186" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrBlue)"/>
  <text x="366" y="185" font-size="8.5" font-weight="700" fill="#1d4ed8">W=100</text>

  <rect x="398" y="164" width="235" height="58" rx="5" fill="#dbeafe" stroke="#1d4ed8"/>
  <text x="515" y="182" font-size="10" font-weight="700" text-anchor="middle" fill="#1e3a8a">BLUE ASG (deployshield-tg)</text>
  <text x="515" y="197" font-size="8.5" text-anchor="middle" fill="#1e40af">2x EC2 t3.micro (Private Subnets)</text>
  <text x="515" y="211" font-size="8" text-anchor="middle" fill="#1e3a8a">Node 22 + Express :3000 (v2.0.0)</text>

  <!-- Green TG & ASG -->
  <line x1="336" y1="244" x2="395" y2="262" stroke="#059669" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrGreen)"/>
  <text x="366" y="268" font-size="8.5" font-weight="700" fill="#059669">W=0</text>

  <rect x="398" y="238" width="235" height="58" rx="5" fill="#d1fae5" stroke="#059669"/>
  <text x="515" y="256" font-size="10" font-weight="700" text-anchor="middle" fill="#065f46">GREEN ASG (deployshield-green-tg)</text>
  <text x="515" y="271" font-size="8.5" text-anchor="middle" fill="#047857">2x EC2 t3.micro (Private Subnets)</text>
  <text x="515" y="285" font-size="8" text-anchor="middle" fill="#065f46">Standby Fleet (Ready for Next Cutover)</text>

  <!-- CloudWatch -->
  <rect x="665" y="185" width="122" height="80" rx="5" fill="#fef3c7" stroke="#d97706"/>
  <text x="726" y="208" font-size="10" font-weight="700" text-anchor="middle" fill="#92400e">CloudWatch</text>
  <text x="726" y="224" font-size="8.2" text-anchor="middle" fill="#78350f">Dashboard:</text>
  <text x="726" y="237" font-size="8" text-anchor="middle" fill="#78350f">DeployShield-Production</text>
  <text x="726" y="251" font-size="8" text-anchor="middle" fill="#78350f">2 Alarms (5XX, Latency)</text>

  <!-- SSM / S3 to EC2 arrow -->
  <path d="M 740 116 L 740 135 L 570 135 L 570 162" fill="none" stroke="#475569" stroke-width="1.4" stroke-dasharray="3,2" marker-end="url(#arr)"/>
  <line x1="263" y1="265" x2="263" y2="306" stroke="#d97706" stroke-width="1.4"/>
  <line x1="263" y1="306" x2="726" y2="306" stroke="#d97706" stroke-width="1.4"/>
  <line x1="726" y1="306" x2="726" y2="267" stroke="#d97706" stroke-width="1.4" marker-end="url(#arr)"/>
  <text x="495" y="317" font-size="8" text-anchor="middle" fill="#92400e">ALB &amp; ASG Metrics (RequestCount, TargetResponseTime, HealthyHostCount, CPUUtilization)</text>
</svg>
<div class="svg-cap">Figure 1: Complete implemented DeployShield Blue-Green architecture in AWS ap-south-1.</div>
</div>
"""


def svg_devops_lifecycle():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 155" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="a2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
  </defs>
  <rect x="6" y="6" width="808" height="143" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="18" y="26" font-size="11.5" font-weight="700" fill="#0f172a">DevOps Lifecycle Mapped to DeployShield</text>
  <!-- 8 stages -->
  <g font-size="9" text-anchor="middle">
    <rect x="16" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#1d4ed8"/><text x="58" y="64" font-weight="700" fill="#1d4ed8">1. Plan</text><text x="58" y="82" fill="#334155">UC03 Spec</text><text x="58" y="96" fill="#64748b">V1 -> V2</text><text x="58" y="110" fill="#64748b">SAVE10 Scope</text>
    <line x1="100" y1="87" x2="113" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="115" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#1d4ed8"/><text x="157" y="64" font-weight="700" fill="#1d4ed8">2. Code</text><text x="157" y="82" fill="#334155">Node / Express</text><text x="157" y="96" fill="#64748b">Terraform</text><text x="157" y="110" fill="#64748b">GitHub main</text>
    <line x1="199" y1="87" x2="212" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="214" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#1d4ed8"/><text x="256" y="64" font-weight="700" fill="#1d4ed8">3. Build</text><text x="256" y="82" fill="#334155">npm ci</text><text x="256" y="96" fill="#64748b">tar.gz Bundle</text><text x="256" y="110" fill="#64748b">Commit SHA</text>
    <line x1="298" y1="87" x2="311" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="313" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#1d4ed8"/><text x="355" y="64" font-weight="700" fill="#1d4ed8">4. Test</text><text x="355" y="82" fill="#334155">Jest (11)</text><text x="355" y="96" fill="#64748b">Supertest</text><text x="355" y="110" fill="#64748b">npm audit</text>
    <line x1="397" y1="87" x2="410" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="412" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#0284c7"/><text x="454" y="64" font-weight="700" fill="#0284c7">5. Release</text><text x="454" y="82" fill="#334155">Amazon S3</text><text x="454" y="96" fill="#64748b">Versioned</text><text x="454" y="110" fill="#64748b">AES-256</text>
    <line x1="496" y1="87" x2="509" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="511" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#059669"/><text x="553" y="64" font-weight="700" fill="#059669">6. Deploy</text><text x="553" y="82" fill="#334155">AWS SSM</text><text x="553" y="96" fill="#64748b">Standby EC2</text><text x="553" y="110" fill="#64748b">ALB Switch</text>
    <line x1="595" y1="87" x2="608" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="610" y="44" width="84" height="86" rx="5" fill="#fff" stroke="#059669"/><text x="652" y="64" font-weight="700" fill="#059669">7. Operate</text><text x="652" y="82" fill="#334155">systemd</text><text x="652" y="96" fill="#64748b">Blue/Green</text><text x="652" y="110" fill="#64748b">Auto Rollback</text>
    <line x1="694" y1="87" x2="707" y2="87" stroke="#1d4ed8" stroke-width="1.5" marker-end="url(#a2)"/>

    <rect x="709" y="44" width="93" height="86" rx="5" fill="#fff" stroke="#d97706"/><text x="755" y="64" font-weight="700" fill="#b45309">8. Monitor</text><text x="755" y="82" fill="#334155">CloudWatch</text><text x="755" y="96" fill="#64748b">/monitor.html</text><text x="755" y="110" fill="#64748b">Grafana k6</text>
  </g>
</svg>
<div class="svg-cap">Figure 2: End-to-end DevOps lifecycle stages implemented in DeployShield.</div>
</div>
"""


def svg_network():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 350" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="nBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/></marker>
    <marker id="nOrange" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/></marker>
    <marker id="nPurple" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#7c3aed"/></marker>
    <marker id="nGreen" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/></marker>
  </defs>

  <rect x="8" y="8" width="804" height="334" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <text x="20" y="28" font-size="12" font-weight="700" fill="#0f172a">VPC Network &amp; Traffic Paths: vpc-08e8435bd04391f4e (10.0.0.0/16)</text>

  <!-- Internet & AWS APIs outside VPC -->
  <rect x="20" y="45" width="120" height="52" rx="6" fill="#eff6ff" stroke="#1d4ed8"/>
  <text x="80" y="67" font-size="10" font-weight="700" text-anchor="middle" fill="#1d4ed8">Customer Browser</text>
  <text x="80" y="83" font-size="8.5" text-anchor="middle" fill="#475569">HTTP Port 80</text>

  <rect x="20" y="220" width="120" height="62" rx="6" fill="#f5f3ff" stroke="#7c3aed"/>
  <text x="80" y="242" font-size="10" font-weight="700" text-anchor="middle" fill="#6d28d9">AWS S3 &amp; SSM</text>
  <text x="80" y="257" font-size="8.5" text-anchor="middle" fill="#475569">npm Registry</text>
  <text x="80" y="270" font-size="8" text-anchor="middle" fill="#64748b">Outbound HTTPS :443</text>

  <!-- IGW -->
  <rect x="175" y="130" width="76" height="58" rx="6" fill="#f1f5f9" stroke="#334155"/>
  <text x="213" y="155" font-size="10" font-weight="700" text-anchor="middle" fill="#0f172a">IGW</text>
  <text x="213" y="170" font-size="7.8" text-anchor="middle" fill="#475569">igw-0ec1dc66</text>

  <!-- Public Subnets Box -->
  <rect x="275" y="42" width="235" height="252" rx="6" fill="#f0fdf4" stroke="#16a34a"/>
  <text x="392" y="60" font-size="10" font-weight="700" text-anchor="middle" fill="#15803d">PUBLIC SUBNETS (IGW Route 0.0.0.0/0)</text>

  <rect x="292" y="72" width="202" height="88" rx="5" fill="#ffffff" stroke="#1d4ed8"/>
  <text x="393" y="90" font-size="9.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">Application Load Balancer</text>
  <text x="393" y="105" font-size="8.2" text-anchor="middle" fill="#334155">SG: deployshield-alb-sg (Port 80)</text>
  <text x="393" y="120" font-size="8" text-anchor="middle" fill="#475569">public-1: 10.0.1.0/24 (ap-south-1a)</text>
  <text x="393" y="134" font-size="8" text-anchor="middle" fill="#475569">public-2: 10.0.2.0/24 (ap-south-1b)</text>
  <text x="393" y="148" font-size="7.8" text-anchor="middle" fill="#059669">Health Checks: GET /health :3000</text>

  <rect x="292" y="185" width="202" height="92" rx="5" fill="#ffffff" stroke="#7c3aed"/>
  <text x="393" y="204" font-size="9.5" font-weight="700" text-anchor="middle" fill="#6d28d9">NAT Gateway (nat-0a8cf87e)</text>
  <text x="393" y="220" font-size="8.2" text-anchor="middle" fill="#334155">Placed in public-1 (ap-south-1a)</text>
  <text x="393" y="235" font-size="8" text-anchor="middle" fill="#475569">Elastic IP attached (eipalloc-08a8)</text>
  <text x="393" y="250" font-size="8" text-anchor="middle" fill="#6d28d9">Outbound ONLY (not customer path!)</text>
  <text x="393" y="264" font-size="7.8" text-anchor="middle" fill="#64748b">Used for SSM, S3, dnf, npm ci</text>

  <!-- Private Subnets Box -->
  <rect x="535" y="42" width="265" height="252" rx="6" fill="#eff6ff" stroke="#1d4ed8"/>
  <text x="667" y="60" font-size="10" font-weight="700" text-anchor="middle" fill="#1e3a8a">PRIVATE SUBNETS (NAT Route 0.0.0.0/0)</text>
  <text x="667" y="74" font-size="8" text-anchor="middle" fill="#475569">SG: deployshield-app-sg · No Public IPs · No SSH</text>

  <rect x="550" y="86" width="235" height="90" rx="5" fill="#ffffff" stroke="#1d4ed8"/>
  <text x="667" y="103" font-size="9.5" font-weight="700" text-anchor="middle" fill="#1d4ed8">private-1: 10.0.11.0/24 (ap-south-1a)</text>
  <text x="667" y="119" font-size="8.2" text-anchor="middle" fill="#0f172a">Blue-1: i-062392374c2700b3f (10.0.11.38)</text>
  <text x="667" y="134" font-size="8.2" text-anchor="middle" fill="#047857">Green-1: i-0a04859b9dcce2977 (10.0.11.81)</text>
  <text x="667" y="150" font-size="7.8" text-anchor="middle" fill="#475569">Ingress: TCP 3000 from ALB SG only</text>
  <text x="667" y="164" font-size="7.8" text-anchor="middle" fill="#475569">IMDSv2 required · 8GB encrypted gp3</text>

  <rect x="550" y="190" width="235" height="90" rx="5" fill="#ffffff" stroke="#059669"/>
  <text x="667" y="207" font-size="9.5" font-weight="700" text-anchor="middle" fill="#059669">private-2: 10.0.12.0/24 (ap-south-1b)</text>
  <text x="667" y="223" font-size="8.2" text-anchor="middle" fill="#0f172a">Blue-2: i-0a80829e3645f8475 (10.0.12.231)</text>
  <text x="667" y="238" font-size="8.2" text-anchor="middle" fill="#047857">Green-2: i-0865a6182c360039b (10.0.12.51)</text>
  <text x="667" y="254" font-size="7.8" text-anchor="middle" fill="#475569">Egress: TCP 443 to 0.0.0.0/0 (via NAT)</text>
  <text x="667" y="268" font-size="7.8" text-anchor="middle" fill="#475569">SSM Agent Online · systemd :3000</text>

  <!-- Arrows -->
  <path d="M 140 71 L 213 71 L 213 128" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#nBlue)"/>
  <path d="M 251 142 L 290 112" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#nBlue)"/>
  <path d="M 494 108 L 548 122" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#nBlue)"/>
  <path d="M 494 122 L 548 220" fill="none" stroke="#059669" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#nGreen)"/>

  <!-- Outbound NAT path -->
  <path d="M 548 250 L 496 235" fill="none" stroke="#7c3aed" stroke-width="1.6" marker-end="url(#nPurple)"/>
  <path d="M 290 235 L 213 235 L 213 190" fill="none" stroke="#7c3aed" stroke-width="1.6" marker-end="url(#nPurple)"/>
  <path d="M 175 170 L 142 238" fill="none" stroke="#7c3aed" stroke-width="1.6" marker-end="url(#nPurple)"/>

  <!-- Legend -->
  <rect x="20" y="302" width="780" height="30" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
  <line x1="34" y1="317" x2="64" y2="317" stroke="#1d4ed8" stroke-width="2.2"/><text x="70" y="321" font-size="8.5" fill="#0f172a">Customer HTTP (:80 -> ALB -> :3000)</text>
  <line x1="275" y1="317" x2="305" y2="317" stroke="#059669" stroke-width="1.8" stroke-dasharray="4,3"/><text x="311" y="321" font-size="8.5" fill="#0f172a">ALB Health Checks (/health :3000)</text>
  <line x1="515" y1="317" x2="545" y2="317" stroke="#7c3aed" stroke-width="1.8"/><text x="551" y="321" font-size="8.5" fill="#0f172a">Outbound EC2 -> NAT -> IGW -> S3 / SSM / npm (:443)</text>
</svg>
<div class="svg-cap">Figure 3: Multi-AZ VPC networking, Security Groups, and distinct customer vs outbound NAT paths.</div>
</div>
"""


def svg_alb_weights():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 190" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <rect x="6" y="6" width="808" height="178" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="18" y="26" font-size="11.5" font-weight="700" fill="#0f172a">ALB Weighted Target Group Scenarios (Listener HTTP :80)</text>

  <!-- Scenario A -->
  <rect x="18" y="38" width="250" height="134" rx="6" fill="#fff" stroke="#1d4ed8"/>
  <text x="143" y="56" font-size="9.8" font-weight="700" text-anchor="middle" fill="#1d4ed8">Scenario A: Blue Active (Current State)</text>
  <rect x="36" y="70" width="90" height="28" rx="4" fill="#eff6ff" stroke="#1d4ed8"/><text x="81" y="88" font-size="9" font-weight="700" text-anchor="middle">ALB :80</text>
  <rect x="158" y="66" width="95" height="32" rx="4" fill="#dbeafe" stroke="#1d4ed8"/><text x="205" y="80" font-size="8.5" font-weight="700" text-anchor="middle">Blue TG</text><text x="205" y="92" font-size="8.5" text-anchor="middle" fill="#1e3a8a">Weight: 100</text>
  <rect x="158" y="108" width="95" height="32" rx="4" fill="#f1f5f9" stroke="#94a3b8"/><text x="205" y="122" font-size="8.5" font-weight="700" text-anchor="middle">Green TG</text><text x="205" y="134" font-size="8.5" text-anchor="middle" fill="#475569">Weight: 0</text>
  <line x1="126" y1="84" x2="158" y2="82" stroke="#1d4ed8" stroke-width="2.5"/>
  <line x1="126" y1="90" x2="158" y2="124" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
  <text x="143" y="160" font-size="8" text-anchor="middle" fill="#475569">100% live users hit Blue (v2.0.0)</text>

  <!-- Scenario B -->
  <rect x="285" y="38" width="250" height="134" rx="6" fill="#fff" stroke="#059669"/>
  <text x="410" y="56" font-size="9.8" font-weight="700" text-anchor="middle" fill="#059669">Scenario B: Green Active (After Switch)</text>
  <rect x="303" y="70" width="90" height="28" rx="4" fill="#ecfdf5" stroke="#059669"/><text x="348" y="88" font-size="9" font-weight="700" text-anchor="middle">ALB :80</text>
  <rect x="425" y="66" width="95" height="32" rx="4" fill="#f1f5f9" stroke="#94a3b8"/><text x="472" y="80" font-size="8.5" font-weight="700" text-anchor="middle">Blue TG</text><text x="472" y="92" font-size="8.5" text-anchor="middle" fill="#475569">Weight: 0</text>
  <rect x="425" y="108" width="95" height="32" rx="4" fill="#d1fae5" stroke="#059669"/><text x="472" y="122" font-size="8.5" font-weight="700" text-anchor="middle">Green TG</text><text x="472" y="134" font-size="8.5" text-anchor="middle" fill="#065f46">Weight: 100</text>
  <line x1="393" y1="84" x2="425" y2="82" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="3,2"/>
  <line x1="393" y1="90" x2="425" y2="124" stroke="#059669" stroke-width="2.5"/>
  <text x="410" y="160" font-size="8" text-anchor="middle" fill="#475569">Verified in Run 49123970027</text>

  <!-- Scenario C -->
  <rect x="552" y="38" width="250" height="134" rx="6" fill="#fff" stroke="#d97706"/>
  <text x="677" y="56" font-size="9.5" font-weight="700" text-anchor="middle" fill="#b45309">Scenario C: Canary Split (Conceptual)</text>
  <rect x="570" y="70" width="90" height="28" rx="4" fill="#fffbeb" stroke="#d97706"/><text x="615" y="88" font-size="9" font-weight="700" text-anchor="middle">ALB :80</text>
  <rect x="692" y="66" width="95" height="32" rx="4" fill="#dbeafe" stroke="#1d4ed8"/><text x="739" y="80" font-size="8.5" font-weight="700" text-anchor="middle">Blue TG</text><text x="739" y="92" font-size="8.5" text-anchor="middle">Weight: 90</text>
  <rect x="692" y="108" width="95" height="32" rx="4" fill="#d1fae5" stroke="#059669"/><text x="739" y="122" font-size="8.5" font-weight="700" text-anchor="middle">Green TG</text><text x="739" y="134" font-size="8.5" text-anchor="middle">Weight: 10</text>
  <line x1="660" y1="84" x2="692" y2="82" stroke="#1d4ed8" stroke-width="2.2"/>
  <line x1="660" y1="90" x2="692" y2="124" stroke="#059669" stroke-width="1.6"/>
  <text x="677" y="160" font-size="7.8" text-anchor="middle" fill="#92400e">Conceptual gradual shift (not in deploy.sh)</text>
</svg>
<div class="svg-cap">Figure 4: ALB Weighted Target Group Routing (DeployShield switches 100/0 atomically; Scenario C illustrates canary concept).</div>
</div>
"""


def svg_oidc_sequence():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 215" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <defs><marker id="sArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/></marker></defs>
  <rect x="6" y="6" width="808" height="203" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="18" y="26" font-size="11.5" font-weight="700" fill="#0f172a">GitHub Actions Keyless OIDC + SSM Blue-Green Sequence</text>

  <!-- Actors -->
  <g font-size="9" font-weight="700" text-anchor="middle">
    <rect x="20" y="38" width="110" height="24" rx="4" fill="#dbeafe" stroke="#1d4ed8"/><text x="75" y="54">GitHub Runner</text>
    <rect x="165" y="38" width="110" height="24" rx="4" fill="#eff6ff" stroke="#1d4ed8"/><text x="220" y="54">GitHub OIDC</text>
    <rect x="310" y="38" width="110" height="24" rx="4" fill="#fef3c7" stroke="#d97706"/><text x="365" y="54">AWS STS / IAM</text>
    <rect x="455" y="38" width="100" height="24" rx="4" fill="#e0f2fe" stroke="#0284c7"/><text x="505" y="54">Amazon S3</text>
    <rect x="590" y="38" width="100" height="24" rx="4" fill="#d1fae5" stroke="#059669"/><text x="640" y="54">SSM + Standby EC2</text>
    <rect x="720" y="38" width="82" height="24" rx="4" fill="#ede9fe" stroke="#7c3aed"/><text x="761" y="54">ALB :80</text>
  </g>
  <g stroke="#94a3b8" stroke-dasharray="3,3">
    <line x1="75" y1="62" x2="75" y2="198"/><line x1="220" y1="62" x2="220" y2="198"/>
    <line x1="365" y1="62" x2="365" y2="198"/><line x1="505" y1="62" x2="505" y2="198"/>
    <line x1="640" y1="62" x2="640" y2="198"/><line x1="761" y1="62" x2="761" y2="198"/>
  </g>
  <g font-size="8.2" fill="#0f172a">
    <line x1="75" y1="80" x2="218" y2="80" stroke="#1e293b" stroke-width="1.4" marker-end="url(#sArr)"/><text x="147" y="76" text-anchor="middle">1. Request JWT (id-token: write)</text>
    <line x1="75" y1="102" x2="363" y2="102" stroke="#1e293b" stroke-width="1.4" marker-end="url(#sArr)"/><text x="220" y="98" text-anchor="middle">2. AssumeRoleWithWebIdentity (immutable sub + aud)</text>
    <line x1="363" y1="120" x2="77" y2="120" stroke="#059669" stroke-width="1.4" marker-end="url(#sArr)"/><text x="220" y="116" text-anchor="middle" fill="#059669">3. Temporary STS Credentials (AccessKey + SessionToken)</text>
    <line x1="75" y1="140" x2="503" y2="140" stroke="#1e293b" stroke-width="1.4" marker-end="url(#sArr)"/><text x="290" y="136" text-anchor="middle">4. Upload deployshield-&lt;env&gt;-&lt;sha&gt;.tar.gz</text>
    <line x1="75" y1="160" x2="638" y2="160" stroke="#1e293b" stroke-width="1.4" marker-end="url(#sArr)"/><text x="357" y="156" text-anchor="middle">5. SSM SendCommand (Download S3, npm ci, systemd, verify :3000)</text>
    <line x1="75" y1="182" x2="759" y2="182" stroke="#1d4ed8" stroke-width="1.6" marker-end="url(#sArr)"/><text x="418" y="178" text-anchor="middle" fill="#1d4ed8">6. Check TargetHealth -> ModifyListener (100/0) -> Public Verify (Rollback if Fail)</text>
  </g>
</svg>
<div class="svg-cap">Figure 5: Keyless OIDC token exchange and automated Blue-Green deployment sequence.</div>
</div>
"""


def svg_rollback_paths():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 185" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <defs><marker id="rArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/></marker></defs>
  <rect x="6" y="6" width="808" height="173" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="18" y="25" font-size="11.5" font-weight="700" fill="#0f172a">Failure Protection: Pre-Switch Rejection vs Post-Switch Rollback</text>

  <!-- Scenario 1 -->
  <rect x="18" y="38" width="784" height="58" rx="5" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="28" y="54" font-size="9.5" font-weight="700" fill="#b91c1c">Scenario 1 — Pre-Switch Failure Rejection (Run 49124631894)</text>
  <g font-size="8.2" text-anchor="middle">
    <rect x="28" y="62" width="135" height="26" rx="4" fill="#fff" stroke="#ef4444"/><text x="95" y="79">FORCE_UNHEALTHY=true</text>
    <line x1="163" y1="75" x2="185" y2="75" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="188" y="62" width="145" height="26" rx="4" fill="#fff" stroke="#ef4444"/><text x="260" y="79">Standby /health -> 503</text>
    <line x1="333" y1="75" x2="355" y2="75" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="358" y="62" width="175" height="26" rx="4" fill="#fff" stroke="#ef4444"/><text x="445" y="79">deploy.sh Aborts BEFORE ALB</text>
    <line x1="533" y1="75" x2="555" y2="75" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="558" y="62" width="232" height="26" rx="4" fill="#dcfce7" stroke="#16a34a"/><text x="674" y="79" fill="#166534" font-weight="700">Production Blue v2 Remains 100% Healthy</text>
  </g>

  <!-- Scenario 2 -->
  <rect x="18" y="106" width="784" height="62" rx="5" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="28" y="122" font-size="9.5" font-weight="700" fill="#b45309">Scenario 2 — Post-Switch Automatic Rollback (Run 49124822731)</text>
  <g font-size="8.2" text-anchor="middle">
    <rect x="28" y="131" width="128" height="26" rx="4" fill="#fff" stroke="#d97706"/><text x="92" y="148">Green Healthy (200)</text>
    <line x1="156" y1="144" x2="176" y2="144" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="179" y="131" width="140" height="26" rx="4" fill="#fff" stroke="#d97706"/><text x="249" y="148">ALB Switch (0 -> 100)</text>
    <line x1="319" y1="144" x2="339" y2="144" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="342" y="131" width="150" height="26" rx="4" fill="#fee2e2" stroke="#dc2626"/><text x="417" y="148">Post-Switch Check Fails</text>
    <line x1="492" y1="144" x2="512" y2="144" stroke="#334155" stroke-width="1.4" marker-end="url(#rArr)"/>
    <rect x="515" y="131" width="275" height="26" rx="4" fill="#dcfce7" stroke="#16a34a"/><text x="652" y="148" fill="#166534" font-weight="700">rollback_listener -> Blue=100 Restored &amp; Verified</text>
  </g>
</svg>
<div class="svg-cap">Figure 6: Pre-switch rejection protects production before cutover; post-switch rollback restores original weights after cutover.</div>
</div>
"""


def svg_native_vs_actual():
    return """
<div class="svg-wrap">
<svg viewBox="0 0 820 150" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif">
  <rect x="6" y="6" width="808" height="138" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="18" y="25" font-size="11.5" font-weight="700" fill="#0f172a">Original UC03 AWS-Native Plan vs Actual Implemented Architecture</text>

  <rect x="18" y="38" width="784" height="42" rx="5" fill="#f1f5f9" stroke="#94a3b8"/>
  <text x="28" y="54" font-size="9" font-weight="700" fill="#475569">UC03 Mandatory Plan (Blocked by CodeDeploy SubscriptionRequiredException on Free Plan):</text>
  <text x="28" y="70" font-size="9" fill="#334155">GitHub  ->  CodePipeline  ->  CodeBuild (buildspec.yml)  ->  S3  ->  [Manual Approval]  ->  CodeDeploy (appspec.yml)  ->  Blue/Green ASG  ->  ALB</text>

  <rect x="18" y="90" width="784" height="44" rx="5" fill="#ecfdf5" stroke="#059669"/>
  <text x="28" y="106" font-size="9" font-weight="700" fill="#065f46">Actual Working DeployShield Pipeline (Zero Paid Upgrade):</text>
  <text x="28" y="122" font-size="9" fill="#0f172a">GitHub (main)  ->  GitHub Actions (Jest + audit)  ->  OIDC STS  ->  S3  ->  AWS SSM (deploy.sh)  ->  Standby ASG  ->  ALB ModifyListener (100/0)</text>
</svg>
<div class="svg-cap">Figure 7: Honest architectural mapping between UC03 syllabus services and the working Free-plan implementation.</div>
</div>
"""
