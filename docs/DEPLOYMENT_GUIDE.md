# DeployShield Deployment & Operations Guide

## 1. Automated CI/CD Deployment (GitHub Actions + OIDC)

Workflow file: [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml)

### Automatic Trigger
Pushes to `main` touching `app/**`, `scripts/**`, `package.json`, `package-lock.json`, `release.json`, or `.github/workflows/deploy.yml` run:
1. `npm ci`
2. `npm test` (Jest + Supertest suite)
3. `npm audit --omit=dev --audit-level=high`
4. GitHub OIDC authentication (`aws-actions/configure-aws-credentials@v4` -> `deployshield-github-actions-role`)
5. Packaging an immutable tarball (`app/`, `scripts/`, `package.json`, `package-lock.json`, `release.json`)
6. Executing `scripts/deploy.sh`

### Manual Workflow Dispatch (Including Failure & Rollback Demos)
From GitHub Actions -> **DeployShield Blue-Green CI/CD** -> **Run workflow**:
- `force_unhealthy = true`: Injects `FORCE_UNHEALTHY=true` on the standby environment so `/health` returns HTTP `503`. `scripts/deploy.sh` rejects the release before modifying ALB weights.
- `simulate_post_switch_failure = true`: Deploys a healthy release to standby, switches ALB traffic, triggers controlled post-switch validation failure, and automatically restores the original ALB listener weights.

## 2. How `scripts/deploy.sh` Executes Blue-Green Switching

1. Queries `aws elbv2 describe-listeners` to capture the exact `OriginalForwardConfig` and determine `ACTIVE_ENV` vs `TARGET_ENV`.
2. Checks healthy target count on `ACTIVE_TG_ARN` to confirm rollback safety.
3. Queries `aws autoscaling describe-auto-scaling-groups` for `TARGET_ASG` `InService` instances and verifies `Online` status in `aws ssm describe-instance-information`.
4. Uploads the immutable commit-keyed archive to `s3://deployshield-artifacts-855203299893/releases/<commit>/...`.
5. Sends `AWS-RunShellScript` via SSM to every standby instance simultaneously:
   - Extracts into `/opt/deployshield/app-release.new`
   - Installs production dependencies (`npm ci --omit=dev`)
   - Atomically swaps `/opt/deployshield/app-release` (cleaning obsolete files)
   - Reads `instance-id` and `availability-zone` from IMDSv2 (`169.254.169.254/latest/api/token`)
   - Writes `/etc/deployshield.env` (`INSTANCE_ID`, `AWS_AZ`, `AWS_REGION`, `GIT_COMMIT`, `DEPLOY_ENV`, `FORCE_UNHEALTHY`)
   - Runs `scripts/start_server.sh` (removes conflicting `.service.d` drop-ins, reloads and restarts `deployshield.service`)
   - Runs `scripts/validate_service.sh` (`http://127.0.0.1:3000/health`)
   - Validates `/version` matches expected `version`, `DEPLOY_ENV`, and `GIT_COMMIT` (rejecting any `bootstrap` placeholder).
6. Polls `aws elbv2 describe-target-health` until all standby targets report `healthy`.
7. Calls `aws elbv2 modify-listener` to route weight `100` to `TARGET_TG_ARN` and `0` to `ACTIVE_TG_ARN`.
8. Polls public `${ALB_URL}/health`, `/`, and `/version` with bounded retries. On failure (or `SIMULATE_POST_SWITCH_FAILURE=true`), invokes `rollback_listener` to restore `OriginalForwardConfig` and verify `${ALB_URL}/version` returns `ACTIVE_ENV`.
9. Writes `s3://deployshield-artifacts-855203299893/releases/latest-${TARGET_ENV}.json` after successful promotion.

## 3. Running Locally

```powershell
npm ci
npm test
npm start
```

Open `http://localhost:3000` for ShopShield and `http://localhost:3000/monitor.html` for the telemetry dashboard.
