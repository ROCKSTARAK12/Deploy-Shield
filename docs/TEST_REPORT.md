# DeployShield Test, Audit, Load & Rollback Report

All figures below come directly from executed commands, GitHub Actions workflow runs, AWS CLI outputs, `k6` exports, and live browser verification during this project.

---

## 1. Automated Unit & Integration Tests (`npm test`)

- **Framework**: Jest `30.5.2` + Supertest `7.3.2`
- **Test File**: [`app/tests/server.test.js`](../app/tests/server.test.js)
- **Result**: **11 passed / 11 total** (`0` skipped, `0` failed)

| # | Test Case | Status |
|---|---|---|
| 1 | Home page should return HTTP 200 with ShopShield HTML | PASS |
| 2 | Monitoring dashboard should return HTTP 200 | PASS |
| 3 | Static CSS and JS assets should return HTTP 200 with valid content types | PASS |
| 4 | Health endpoint should return HTTP 200 when healthy | PASS |
| 5 | Unhealthy release should return HTTP 503 | PASS |
| 6 | `FORCE_UNHEALTHY` env var should trigger HTTP 503 for fault-injection testing | PASS |
| 7 | Version endpoint should return release details and `DEPLOY_ENV` override | PASS |
| 8 | Coupon feature flag should follow release features independently of environment | PASS |
| 9 | Application info endpoint should return runtime metadata | PASS |
| 10 | Invalid route should return HTTP 404 | PASS |
| 11 | Security headers should be enabled without `upgrade-insecure-requests` | PASS |

---

## 2. Production Dependency Security Audit

- **Command**: `npm audit --omit=dev --audit-level=high`
- **Result**: `found 0 vulnerabilities` (also verified inside GitHub Actions runs)

---

## 3. Browser UI & Functional Verification

Verified via headless browser automation against both local (`http://localhost:3099`, v1.0.0) and live AWS ALB (`http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com`, v2.0.0):
- **Desktop (`1280x800`) & Mobile (`390x844`)**: Responsive grid, zero horizontal overflow, 7 SVG visuals rendered cleanly, CSS/JS returned HTTP 200.
- **Storefront Features**: Category filter (`All` / `Audio` / `Accessories`), search (`mouse`), price sort (`low` / `high`), add to bag, `+` / `-` quantity controls, explicit `Remove`, `localStorage` persistence across reload, and simulated demo order submission (`SS-*` confirmation ID).
- **v2.0.0 Coupon (`SAVE10`)**: Verified `₹4,499` subtotal -> `-₹450` (`10%`) -> `₹4,049` total, persisted across page reload.
- **Monitor Dashboard (`/monitor.html`)**: Verified live `Version 2.0.0`, `BLUE ENVIRONMENT`, `i-062392374c2700b3f`, `ap-south-1` / `ap-south-1a`, commit `c723aa8`, measured response time (`30 ms`), health history bar, and updated pipeline diagram.
- **Console Notice**: Zero JS runtime errors. Chromium emitted 1 expected security notice on the HTTP-only ALB origin (`Cross-Origin-Opener-Policy` ignored over non-HTTPS).

---

## 4. Synthetic Load Testing (`Grafana k6 v2.4.0`)

Script: [`load-tests/blue-green-test.js`](../load-tests/blue-green-test.js) hitting `/`, `/store.css`, `/store.js`, `/health`, and `/version` against `http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com`.

### Run A: Baseline Load Test (Blue v1.0.0)
- **Scope**: 8 VUs for 20s (`load-tests/results/baseline-v1.json`)
- **Total Requests**: `1,200` (`55.48 req/s`)
- **Failed Requests**: `0 / 1,200` (`0.00%`)
- **Checks Passed**: `1,440 / 1,440` (`100.00%`)
- **Latency**: Average `36.62 ms`, Median `30.14 ms`, p95 `64.16 ms`, Max `560.22 ms`
- **Observed Responses**: `blue_responses = 240`, `v1_responses = 240`

### Run B: Live Blue-Green Transition Load Test (Green v1.0.0 -> Blue v2.0.0)
- **Scope**: 25 VUs for 95s (`load-tests/results/transition-v1-to-v2.json`), executed concurrently during GitHub Actions Run `49124402578`
- **Total Requests**: `17,970` (`187.94 req/s`)
- **Failed Requests**: `0 / 17,970` (`0.00%`)
- **Checks Passed**: `21,564 / 21,564` (`100.00%`)
- **Latency**: Average `32.22 ms`, Median `26.90 ms`, p95 `40.94 ms`, Max `4,762.60 ms`
- **Observed Release Transition**: `green_responses / v1_responses = 1,417` -> `blue_responses / v2_responses = 2,177`
- **Conclusion**: Within the measured 95-second 25-VU test window, zero HTTP requests failed across the live ALB target-group weight cutover.

---

## 5. CI/CD, Pre-Switch Protection & Post-Switch Rollback Verification

| Run | Trigger / Commit | Direction | Outcome | Evidence |
|---|---|---|---|---|
| `49123970027` | Push `ea42d9a` (v1.0.0) | Blue -> Green | **Success** | [Run 49123970027](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49123970027) |
| `49124402578` | Push `c723aa8` (v2.0.0) | Green -> Blue | **Success** | [Run 49124402578](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124402578) |
| `49124631894` | `force_unhealthy=true` | Green standby rejected (`503`) | **Rejected (Expected Failure)** | [Run 49124631894](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124631894) |
| `49124822731` | `simulate_post_switch_failure=true` | Blue -> Green -> Rollback to Blue | **Rolled Back (Expected Failure)** | [Run 49124822731](https://github.com/ROCKSTARAK12/Deploy-Shield/actions/runs/49124822731) |

- **Scenario 1 (`49124631894`)**: Both Green instances returned HTTP `503`; `scripts/deploy.sh` aborted before modifying ALB listener weights; Blue continued serving `v2.0.0` at weight `100`.
- **Scenario 2 (`49124822731`)**: Standby Green healed (`unhealthy -> healthy`), received `100` weight, simulated post-switch failure invoked `rollback_listener`, restored `blue = 100 / green = 0`, and confirmed public `/version` returned `blue` (`v2.0.0`, `c723aa8`).

---

## 6. CloudWatch Metrics & Alarms Verification

- **Dashboard**: `DeployShield-Production` (`ap-south-1`)
- **Observed Metrics (last 30m window)**: ALB `RequestCount` peaked at `18,204` during the `20:25+05:30` load test window; `TargetResponseTime` averaged `~0.00198 s` (`1.98 ms`).
- **Alarms**: `deployshield-alb-target-5xx-high` (`OK`) and `deployshield-alb-high-latency` (`OK`).
