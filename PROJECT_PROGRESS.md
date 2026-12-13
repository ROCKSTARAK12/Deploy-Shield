# DeployShield Project Progress Report

Last Updated: 2026-12-13

## Phase Checklist

- [x] **Phase A — Complete Project Audit**
- [x] **Phase B — Professional Functional E-Commerce Application**
- [x] **Phase C — Application Testing and Security**
- [x] **Phase D — Verify and Deploy Blue V1**
- [x] **Phase E — Complete GitHub Actions OIDC Integration**
- [x] **Phase F — Complete Automated Blue-Green Deployment Engine**
- [x] **Phase G — Complete GitHub Actions CI/CD Workflow**
- [x] **Phase H — Deploy Green V2 and Verify Live Traffic Switching**
- [x] **Phase I — Real Load Testing**
- [x] **Phase J — Failure Protection and Rollback Demonstration**
- [x] **Phase K — CloudWatch Monitoring**
- [x] **Phase L — Infrastructure and Security Review**
- [x] **Phase M — Documentation and Architecture Diagram**
- [x] **Phase N — College Demonstration Preparation**
- [x] **Phase O — Viva Preparation**
- [x] **Phase P — Final End-to-End Verification**

---

## Summary of Verified Execution

- **Blue V1 Rolling Baseline**: Deployed cleanly to `i-062392374c2700b3f` and `i-0a80829e3645f8475` via target draining/re-registration.
- **OIDC Fix & CI/CD Validation (Run `49123970027`)**: Diagnosed GitHub immutable subject claim (`use_immutable_subject: true`), updated `infrastructure/github-oidc.tf`, and verified automated Blue -> Green deployment of `ea42d9a`.
- **v2.0.0 Deployment & Live Transition Load Test (Run `49124402578`)**: Automated Green v1 -> Blue v2 (`c723aa8`) cutover with `SAVE10` coupon feature enabled. Concurrent `k6` 25-VU 95s test recorded `17,970` requests, `0` failures (`0.00%`), `32.22 ms` avg latency, `40.94 ms` p95 latency, and `1,417` v1 -> `2,177` v2 responses.
- **Scenario 1 Pre-Switch Rejection (Run `49124631894`)**: `FORCE_UNHEALTHY=true` caused HTTP `503` on standby Green; `scripts/deploy.sh` aborted before modifying ALB; Blue v2 remained healthy at weight `100`.
- **Scenario 2 Post-Switch Rollback (Run `49124822731`)**: Controlled post-switch failure triggered `rollback_listener`, restoring ALB listener weights to `blue=100, green=0` and verifying healthy `v2.0.0` restoration.
- **CloudWatch Monitoring**: Created `DeployShield-Production` dashboard and 2 alarms (`deployshield-alb-target-5xx-high`, `deployshield-alb-high-latency`); verified `18,204` RequestCount datapoint and `OK` alarm states.
- **Documentation**: Created `README.md`, `docs/ARCHITECTURE.md`, `docs/DEPLOYMENT_GUIDE.md`, `docs/TEST_REPORT.md`, `docs/DEMO_GUIDE.md`, `docs/VIVA_PREPARATION.md`, `docs/PROJECT_REPORT.md`, `docs/CLEANUP_GUIDE.md`, and the three PDF books (`DeployShield_Complete_Viva_Masterbook.pdf`, `DeployShield_Last_Minute_Revision.pdf`, `DeployShield_Live_Demo_Guide.pdf`).
- **Viva Start State Restored (2026-12-13 21:20 IST)**:
  - `main` (`5d52a19`, `7d4deec`) serves **ShopShield V1 (`1.0.0`, `coupon: false`)** on **Blue** (`100%` ALB weight) via GitHub Actions Runs `49129781268` and `49129906771`; **Green** stands by healthy at `0%` ALB weight.
  - **V2 (`2.0.0`, `SAVE10`)** is tested (`11/11` pass, `0` vulns) and staged on `origin/release/v2-save10` (`230f32c`) without premature deployment.
  - Viva PowerShell helpers ready: `demo/trigger-v2-deploy.ps1` and `demo/rollback-to-blue.ps1`.
