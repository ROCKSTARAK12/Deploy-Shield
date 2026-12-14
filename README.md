# DeployShield

### Blue-Green CI/CD Pipeline for a Web Application on AWS

DeployShield demonstrates how to release a Node.js application onto a replacement EC2 fleet, validate it, and switch user traffic through an Application Load Balancer. Failed validation can reject a release before cutover or trigger automatic traffic rollback after cutover.

Built as a college DevOps project using **Terraform, GitHub, AWS CodePipeline, CodeBuild and CodeDeploy**.

## Project status

| Capability | Verified status |
|---|---|
| GitHub-triggered source, build and deployment | Working on `codex/demo-blue-green` |
| Automated Jest/Supertest tests | Included in CodeBuild |
| Blue-green EC2 replacement and ALB traffic switch | Verified |
| Unhealthy release rejection before traffic switch | Verified |
| Automatic rollback after post-switch validation failure | Verified |
| Dashboard browser rendering and runtime metadata | Verified |
| ShopShield ecommerce integration | Imported and tested locally; not included in this README-only commit |
| Dedicated SAST / secret scanning in CI | Not configured |

> This branch documents the AWS-native CodePipeline/CodeDeploy implementation. The repository's `main` branch has evolved separately and contains a different GitHub Actions/SSM implementation. Do not mix their Terraform states, account IDs, workflows or deployment commands.

## Architecture

```mermaid
flowchart TD
    Developer[Developer changes application] --> GitHub[GitHub feature branch]
    GitHub --> Connection[AWS CodeConnections]
    Connection --> Pipeline[AWS CodePipeline]
    Pipeline --> Build[CodeBuild: npm ci and Jest tests]
    Build --> Tests{Tests pass?}
    Tests -->|No| Stop[Stop: live release unchanged]
    Tests -->|Yes| S3[S3 deployment artifact]
    S3 --> Deploy[CodeDeploy: provision replacement fleet]
    Deploy --> Install[Install and start application]
    Install --> Health{Health validation passes?}
    Health -->|No| Reject[Reject replacement: preserve live fleet]
    Health -->|Yes| Switch[ALB switches traffic]
    Switch --> PostCheck{Post-traffic validation passes?}
    PostCheck -->|Yes| Live[New release live]
    PostCheck -->|No| Rollback[Restore previous healthy fleet]

    Browser[User browser] --> ALB[Public Application Load Balancer]
    ALB --> Fleet[Active EC2 fleet in private subnets]
```

**Terraform** manages the infrastructure. **IAM** controls service permissions. **CloudWatch** provides build logs, ALB metrics and an error alarm. A **NAT Gateway** provides outbound connectivity for private application instances.

## What the demo proves

1. Push a release change to the configured GitHub branch.
2. CodePipeline retrieves the exact source revision.
3. CodeBuild installs locked dependencies and runs automated tests.
4. The deployment artifact is stored in a private, versioned, encrypted S3 bucket.
5. CodeDeploy provisions a replacement Auto Scaling fleet and executes lifecycle hooks.
6. Application health is checked before traffic reaches the replacement.
7. ALB traffic moves to the replacement after validation.
8. A post-traffic failure can trigger automatic rollback to the previous healthy fleet.

The dashboard's Blue/Green colour is release metadata. The actual deployment evidence is the replacement instance, CodeDeploy lifecycle events, ALB traffic routing and source commit.

## Application and endpoints

The deployed baseline application displays release version, health, EC2 instance ID, AWS region, Availability Zone, source commit and uptime.

| Endpoint | Purpose |
|---|---|
| `/` | Application home page |
| `/health` | HTTP 200 when healthy; HTTP 503 when unhealthy |
| `/version` | Version, release and source commit |
| `/api/info` | Application runtime metadata |

ShopShield is an ecommerce application available on `main` and imported into the local working tree for integration. It adds a storefront, product search/filtering, a browser-persisted cart, simulated checkout and a feature-flagged `SAVE10` coupon. Its monitor is `/monitor.html`. These are demo shopping features, not real payment processing or a persistent order database. They are not part of the deployed baseline until the app integration is separately committed and deployed.

## AWS components

| Component | Responsibility |
|---|---|
| CodeConnections | GitHub authorization and source access |
| CodePipeline V2 | Source, BuildAndTest and BlueGreenDeploy stages |
| CodeBuild | Dependency installation, tests and artifact packaging |
| CodeDeploy | EC2 blue-green lifecycle and automatic rollback |
| S3 | Deployment artifacts with versioning, encryption and public access blocked |
| EC2 / Launch Template / Auto Scaling | Private application fleets, IMDSv2 and encrypted EBS |
| Application Load Balancer | Public HTTP endpoint and healthy-target routing |
| VPC / subnets / route tables / IGW | Public/private network across two AZs |
| NAT Gateway | Private fleet outbound internet access |
| IAM | Service roles, instance profile and scoped custom policies |
| Systems Manager | Managed-instance access; AMI parameter lookup |
| CloudWatch | Build logs, metrics and ALB target-5xx alarm |

## Run locally

Prerequisites: Git, Node.js and npm. Node 24 was used locally; CodeBuild currently selects Node 22. Use `npm ci` to respect the committed lockfile.

```powershell
git clone --branch codex/demo-blue-green https://github.com/ROCKSTARAK12/Deploy-Shield.git
Set-Location Deploy-Shield
npm.cmd ci
# Create only when .env does not already exist:
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd test
npm.cmd start
```

Open **http://localhost:3000**. For another port:

```powershell
$env:PORT = '3001'
npm.cmd start
```

On Linux/macOS, use `npm` instead of `npm.cmd`.

### Configuration

| Setting | Purpose |
|---|---|
| `PORT` | Application listening port; default 3000 |
| `NODE_ENV` | Runtime environment |
| `AWS_REGION`, `AWS_AZ`, `INSTANCE_ID` | Runtime display metadata |
| `GIT_COMMIT` | Local fallback commit metadata |
| `PUBLIC_HTTPS` | Enable HTTPS upgrade/HSTS only after a public HTTPS listener exists |
| `release.json` | Release version, display colour and health flag |

For the HTTP-only demo, keep `PUBLIC_HTTPS=false`. Forcing HTTPS without an HTTPS listener prevents browser assets from loading.

## Tests and security

```powershell
npm.cmd test
npm.cmd run test:coverage
npm.cmd audit --omit=dev
```

Tests cover application routes, static assets, healthy/unhealthy responses, runtime metadata, unknown routes and transport-security headers. The local ShopShield integration additionally tests its feature flags and monitoring page.

**Current CI runs `npm test`; it does not run a dedicated SAST, secret scanner or dependency-audit gate.** A manual dependency audit is separate from an automated CI security scan. Helmet headers, IAM restrictions and Security Groups are security controls, not a substitute for source-code scanning.

## Terraform preparation

Prerequisites: Terraform >=1.10, AWS CLI v2 and authenticated temporary credentials for the intended account. The tracked provider lockfile pins the provider package; do not casually upgrade it.

```powershell
Set-Location infrastructure
# Copy only when missing, then edit for YOUR account:
if (!(Test-Path terraform.tfvars)) {
    Copy-Item terraform.tfvars.example terraform.tfvars
}
Set-Location ..
./scripts/validate-terraform.ps1
```

Configure the confirmed `expected_account_id`, profile and authorized connection ARN in ignored `terraform.tfvars`. The provider's account guard rejects a different account.

The validation helper runs formatting checks, backend-disabled initialization and schema validation. Its explicit registry configuration avoids an old machine-wide plugin mirror hiding the locked provider.

**Cloning this repository does not transfer AWS resource ownership or Terraform state.** This demo uses local state. Preserve it, avoid concurrent Terraform operations and never apply a new empty state against resources owned by another checkout/account. Review a plan and costs before any deployment. Do not automatically import or migrate another person's state.

## Classroom demonstration

1. Open the live application and record its current version/instance.
2. Edit `release.json` to a new version with `healthy: true`.
3. Commit only the intended release change and push to the configured branch.
4. Show CodePipeline's Source, BuildAndTest and BlueGreenDeploy stages.
5. Open CodeBuild logs and CodeDeploy lifecycle events.
6. After success, refresh the application and compare version, commit and instance ID.
7. Show the previously verified failed deployment and automatic rollback history.

```powershell
git branch --show-current
git --no-pager diff -- release.json
git add release.json
git commit -m "demo: release next application version"
git push
```

Setting `healthy: false` can fail unit tests before deployment. That demonstrates a CI gate; it is not the same as a controlled post-deployment rollback exercise.

## Repository map

```text
app/                         Express application, browser assets and tests
release.json                 Release metadata and feature configuration
buildspec.yml                CodeBuild test/build/artifact instructions
appspec.yml                  CodeDeploy file mapping and lifecycle hooks
infrastructure/              Networking, IAM, compute, pipeline and monitoring
infrastructure/templates/    EC2 bootstrap template
scripts/deploy/              Install, stop, start and validation hooks
scripts/package-demo.py      Allowlisted deployment ZIP generation
scripts/observe-demo.py      Public availability sampling
scripts/validate-terraform.ps1 Safe local Terraform checks
scripts/cleanup-demo.py      Cleanup inventory; destructive mode is opt-in
DEMO_RUNBOOK.md               Demo and cleanup procedure
```

## Costs, cleanup and limitations

This is a **short-lived educational demo**, not a production-readiness claim.

- ALB, NAT, running EC2, disks, public IPv4, build execution and stored artifacts can incur charges. Closing a browser/laptop does not stop them.
- CodeDeploy uses `KEEP_ALIVE` so old fleets can be inspected. Repeated deployments can retain additional billable instances.
- The initial fleet has one instance; two AZ subnets do not alone make the application highly available.
- The demo uses one NAT Gateway and HTTP without a custom TLS certificate.
- Terraform state is local. Remote state/locking, restricted human access, multi-instance HA, HTTPS and automated security scanning are future improvements.
- Availability sampling does not prove zero downtime between samples.

After the demo, review [DEMO_RUNBOOK.md](DEMO_RUNBOOK.md). The cleanup helper defaults to **dry-run**. Its destructive mode handles retained CodeDeploy fleets and versioned artifacts; the remaining Terraform stack must also be removed to stop ALB/NAT charges. Never run destructive cleanup while the demo is still needed. Verify leftovers and billing after cleanup.

## License

`package.json` declares **ISC**. No standalone license file is currently included on this branch.
