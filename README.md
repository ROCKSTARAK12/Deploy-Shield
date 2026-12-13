# DeployShield — Blue-Green CI/CD Pipeline for ShopShield on AWS

**DeployShield** is an end-to-end AWS DevOps project implementing a genuine, bidirectional **Blue-Green CI/CD pipeline** for **ShopShield**, a functional Node.js/Express e-commerce storefront.

- **Live Storefront**: `http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com`
- **Live Deployment Monitor**: `http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/monitor.html`
- **AWS Region**: `ap-south-1` (Mumbai)

---

## Real-World Business Problem & Solution

Deploying new e-commerce releases directly onto live servers risks service interruption, broken checkout flows, and slow recovery if an update fails. DeployShield solves this by running two identical multi-AZ EC2 fleets (**Blue** and **Green**) behind an **Application Load Balancer (ALB)**. Every push to `main` runs automated tests and security audits in **GitHub Actions**, authenticates via **OIDC** (no static AWS keys), uploads an immutable release archive to **Amazon S3**, deploys onto the standby fleet using **AWS Systems Manager (SSM)**, validates health and version metadata, and atomically switches ALB listener weights (`100` / `0`), with automatic rollback if post-switch validation fails.

> **AWS Free Account Adaptation:** AWS CodeDeploy returns `SubscriptionRequiredException` on the project's AWS Free account plan. Rather than upgrading to a paid plan, DeployShield implements genuine Blue-Green deployment using **GitHub Actions (OIDC) + S3 + AWS SSM + ALB weighted target groups**. `buildspec.yml` and `appspec.yml` are retained in the repository for reference from the initial AWS-native design and are **not** executed by the active pipeline.

---

## Architecture Diagram

```mermaid
flowchart LR
    Dev[Git Push to main] --> GHA[GitHub Actions Runner]
    GHA --> Tests[npm ci + Jest/Supertest + npm audit]
    Tests --> OIDC[GitHub OIDC -> IAM Role STS Token]
    OIDC --> S3[(Amazon S3 Private Bucket)]
    OIDC --> SSM[AWS SSM Run Command]
    S3 --> Standby[Standby ASG: Blue or Green EC2s]
    SSM --> Standby
    Standby --> LocalCheck[Localhost /health & /version Check]
    LocalCheck --> TGCheck[ALB TargetHealth Check]
    TGCheck --> Switch[ALB ModifyListener 100 / 0]
    Switch --> PublicCheck{Public ALB Validation}
    PublicCheck -->|Pass| Done[Release Live + S3 Pointer Updated]
    PublicCheck -->|Fail| Rollback[Restore Original Listener Weights]
    ALB[Public ALB :80] --> BlueTG[Blue TG: 2x EC2]
    ALB --> GreenTG[Green TG: 2x EC2]
    ALB --> CW[CloudWatch Dashboard & Alarms]
```

---

## Application Features (ShopShield)

- **Storefront (`/`)**: 6 everyday electronics products with custom SVG visuals, realistic INR pricing, search, category filtering (`All`, `Audio`, `Accessories`), price sorting, cart quantity (`+` / `-` / `Remove`), `localStorage` cart & coupon persistence across Blue-Green switches, and simulated demo checkout.
- **Release Feature Decoupling**:
  - **v1.0.0**: Core storefront, search, filtering, cart, and demo checkout.
  - **v2.0.0**: Adds `SAVE10` 10% discount coupon and release offer banner controlled by `release.json` (`features.coupon` / `version`) rather than environment color (`blue` vs `green`), ensuring v2 features stay active regardless of which slot serves production.
- **Telemetry Monitor (`/monitor.html`)**: Live backend version, active slot (`BLUE`/`GREEN`), EC2 instance ID, AZ, Git commit, uptime, measured browser response time, HTTP status, 30-check history bar, browser-observed sample counter, and accurate pipeline diagram.

---

## AWS Services Actually Used

| Service | Purpose in Active Architecture |
|---|---|
| **Amazon VPC** | Isolated `10.0.0.0/16` network across `ap-south-1a` & `ap-south-1b` with 2 public subnets, 2 private subnets, IGW, and NAT Gateway |
| **Amazon EC2 & ASG** | `deployshield-blue-asg` (2x `t3.micro`) & `deployshield-green-asg` (2x `t3.micro`) in private subnets with IMDSv2 required & encrypted EBS |
| **Application Load Balancer** | Public HTTP:80 ALB (`deployshield-alb`) routing via weighted Blue (`deployshield-tg`) and Green (`deployshield-green-tg`) target groups |
| **Amazon S3** | Private, AES-256 encrypted, versioned artifact bucket (`deployshield-artifacts-855203299893`) |
| **AWS Systems Manager** | Secure remote deployment execution via `AWS-RunShellScript` with zero SSH ports or keys |
| **AWS IAM & GitHub OIDC** | Keyless CI/CD federation (`deployshield-github-actions-role`) scoped to `ROCKSTARAK12/Deploy-Shield` `main` branch & `Project=deployshield` EC2 tags |
| **Amazon CloudWatch** | Dashboard `DeployShield-Production` + alarms `deployshield-alb-target-5xx-high` & `deployshield-alb-high-latency` |

*(Unused legacy resources `deployshield-build` CodeBuild project, CodeStar connection, and CodeDeploy/CodePipeline IAM roles remain from an earlier design attempt and are not active in deployments.)*

---

## Verified CI/CD, Load Test & Rollback Results

- **Unit & Integration Tests**: `11 / 11` passed (`npm test`, Jest + Supertest)
- **Security Audit**: `0` high/critical vulnerabilities (`npm audit --omit=dev --audit-level=high`)
- **Live Deployment Runs**:
  - Blue v1 -> Green v1 (`ea42d9a`): [Run 49123970027](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49123970027) — **Success**
  - Green v1 -> Blue v2 (`c723aa8`, `SAVE10` enabled): [Run 49124402578](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124402578) — **Success**
- **k6 Transition Load Test (25 VUs, 95s during Green v1 -> Blue v2 cutover)**:
  - **Total Requests**: `17,970` (`187.94 req/s`) | **Failed**: `0` (`0.00%`)
  - **Latency**: Average `32.22 ms`, p95 `40.94 ms`
  - **Observed Cutover**: `1,417` v1 responses -> `2,177` v2 responses with zero failed requests during the measured window
- **Pre-Switch Failure Rejection (`force_unhealthy=true`)**: [Run 49124631894](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124631894) — Standby HTTP `503` rejected before ALB switch; production unaffected.
- **Post-Switch Rollback (`simulate_post_switch_failure=true`)**: [Run 49124822731](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124822731) — Listener automatically restored to `blue=100 / green=0` and verified live.

---

## Repository Structure

```text
DeployShield/
├── .github/workflows/deploy.yml   # GitHub Actions OIDC CI/CD pipeline
├── app/
│   ├── server.js                  # Express app, Helmet CSP, /health, /version, /api/info
│   ├── public/                    # ShopShield storefront & /monitor.html dashboard
│   └── tests/server.test.js       # Jest + Supertest test suite
├── docs/                          # Architecture, deployment, test, demo, viva & cleanup guides
├── infrastructure/                # Terraform configuration (VPC, ALB, ASGs, OIDC, CloudWatch)
├── load-tests/blue-green-test.js  # Grafana k6 load test script
├── scripts/
│   ├── deploy.sh                  # Bidirectional Blue-Green deployment & rollback engine
│   ├── start_server.sh            # systemd service writer & restarter
│   ├── validate_service.sh        # Localhost /health retry verifier
│   ├── install_dependencies.sh    # Legacy CodeDeploy hook (retained)
│   └── stop_server.sh             # Legacy CodeDeploy hook (retained)
├── release.json                   # Release version, health flag & feature flags
├── appspec.yml / buildspec.yml    # Retained from initial CodeDeploy/CodeBuild design
└── PROJECT_PROGRESS.md            # Running implementation log
```

---

## Documentation Index

- [Architecture Details](docs/ARCHITECTURE.md)
- [Deployment & Operations Guide](docs/DEPLOYMENT_GUIDE.md)
- [Test, Load & Rollback Report](docs/TEST_REPORT.md)
- [College Demonstration Guide](docs/DEMO_GUIDE.md)
- [Viva Preparation (55 Q&As)](docs/VIVA_PREPARATION.md)
- [Project Report](docs/PROJECT_REPORT.md)
- [AWS Cost & Cleanup Guide](docs/CLEANUP_GUIDE.md)

---

## Known Limitations & Future Improvements

- **HTTP Demo Endpoint**: Served over HTTP:80 (Helmet `upgradeInsecureRequests` and HSTS disabled for demo compatibility; HTTPS via Route 53 + ACM is required in production).
- **Static ASG Desired Capacity**: Blue and Green ASGs maintain desired capacity (`2`) for multi-AZ availability; dynamic scaling policies are not configured.
- **ASG Boot Recovery**: `user-data.sh` starts `bootstrap.js` on new ASG replacements; reading `s3://.../releases/latest-<env>.json` at boot is documented as a future Launch Template improvement.
- **Future Enhancements**: Canary traffic shifting (`10% -> 50% -> 100%`), AWS WAF, remote Terraform S3 state locking, and CloudWatch-triggered automated rollback hooks.
