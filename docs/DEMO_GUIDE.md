# DeployShield College Demonstration Guide (5–10 Minutes)

## 1. Opening Speech (30 Seconds)

> "Good morning/afternoon respected examiners. Our project is **DeployShield**, demonstrating a zero-downtime **Blue-Green CI/CD Pipeline** on AWS for **ShopShield**, a live e-commerce storefront.
> In real-world e-commerce, deploying new features directly onto live production servers risks downtime, broken checkouts, and painful rollbacks. DeployShield solves this by maintaining two identical isolated environments—Blue and Green—behind an Application Load Balancer, and automating build, testing, S3 artifact packaging, AWS SSM deployment, health verification, traffic switching, and automatic rollback using GitHub Actions and Terraform."

---

## 2. Live 20-Step Demonstration Sequence

### Step 1–3: Business Problem & Live Storefront
1. Open ShopShield in the browser:
   `http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com`
2. Demonstrate real shopping flows:
   - Category filtering (`Audio`, `Accessories`), search (`mouse`), price sorting.
   - Add items to Bag, update quantities (`+` / `-`), apply coupon `SAVE10` (10% discount in v2.0.0), reload page to show `localStorage` persistence, and submit a demo order.

### Step 4–7: AWS Blue-Green Infrastructure Tour
Run these commands in PowerShell (after initializing `AWS_PROFILE=deployshield` and `AWS_DEFAULT_REGION=ap-south-1`):
```powershell
# Show running Blue and Green EC2 instances (private subnets, no public IPs)
aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].[InstanceId,Tags[?Key=='Name'].Value|[0],PrivateIpAddress,Placement.AvailabilityZone]" --output table

# Show Auto Scaling Groups
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names deployshield-blue-asg deployshield-green-asg --query "AutoScalingGroups[].[AutoScalingGroupName,DesiredCapacity,Instances[].InstanceId]" --output json

# Show ALB Listener Weighted Routing & Target Health
aws elbv2 describe-listeners --listener-arns "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/a264e1807d5cfa58/3f53acebf96dcac9" --query "Listeners[0].DefaultActions[0].ForwardConfig.TargetGroups"
aws elbv2 describe-target-health --target-group-arn "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-tg/e7c696f982d4491f" --query "TargetHealthDescriptions[].[Target.Id,TargetHealth.State]" --output table
aws elbv2 describe-target-health --target-group-arn "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-green-tg/61a4e478d673ba04" --query "TargetHealthDescriptions[].[Target.Id,TargetHealth.State]" --output table

# Validate Terraform configuration
terraform -chdir=infrastructure validate
```
Also open `/monitor.html` (`http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/monitor.html`) to show live instance ID, AZ, commit SHA, response time, and architecture pipeline.

### Step 8–16: Synthetic Load Test + Live Release Switch
1. Start synthetic load traffic in Terminal 1:
```powershell
$env:VUS = "15"
$env:DURATION = "90s"
E:\Tools\k6\k6.exe run load-tests/blue-green-test.js
```
2. Trigger a deployment via GitHub Actions (either push a small release bump to `main` or click **Run workflow** on `DeployShield Blue-Green CI/CD` in GitHub Actions).
3. Show GitHub Actions steps in the browser:
   - Jest + Supertest unit tests & `npm audit`
   - OIDC token exchange (`aws-actions/configure-aws-credentials@v4`, zero static AWS keys)
   - S3 artifact upload (`aws s3 ls s3://deployshield-artifacts-855203299893/releases/ --recursive`)
   - SSM deployment & `/health` + `/version` checks on standby instances
   - ALB listener switch (`100 -> 0` and `0 -> 100`)
4. Refresh ShopShield and `/monitor.html` to show the active environment flipped seamlessly while `k6` continues with 0% HTTP failure.

### Step 17–18: Failure Protection & Automatic Rollback
1. **Pre-Switch Failure Demo**: Run workflow with `force_unhealthy = true`. Show standby instances returning HTTP `503`, `scripts/deploy.sh` aborting before modifying the ALB, and production remaining 100% healthy.
2. **Post-Switch Rollback Demo**: Run workflow with `simulate_post_switch_failure = true` (or point to the recorded rollback run logs). Show traffic switching, controlled validation failure triggering `rollback_listener`, and ALB weights restored immediately to the healthy prior environment.

### Step 19: CloudWatch Monitoring
Open **AWS Console -> CloudWatch -> Dashboards -> `DeployShield-Production`** (in `ap-south-1`) to show live RequestCount, TargetResponseTime, HTTP 5XX, HealthyHostCount (Blue vs Green), and ASG CPU utilization alongside the two CloudWatch alarms.

### Step 20: Closing Speech (20 Seconds)
> "To summarize, DeployShield verified 11/11 automated application tests, 0 high/critical production dependency vulnerabilities, 0 failed requests out of 17,970 requests during a live 25-VU Blue-Green cutover, pre-switch 503 rejection, and automatic post-switch ALB rollback. We also documented current limitations—such as HTTP-only demo traffic without an ACM TLS certificate and static desired ASG capacity—and a clear roadmap for production readiness. Thank you, we are ready for your questions."

---

## 3. Screen-Recording Script (For Required Release & Rollback Video)

If recording the demo video manually (using OBS Studio or Windows Game Bar `Win + G`):
1. **0:00–0:45**: Show ShopShield `/` and `/monitor.html` side by side with active environment and version.
2. **0:45–1:30**: Start `k6` load test (`15 VUs`, `90s`) in terminal and push/dispatch a release in GitHub Actions.
3. **1:30–2:45**: Show GitHub Actions job logs (`OIDC` -> `S3` -> `SSM` -> `ALB switch`), then show `k6` finishing with 0% failure and `/monitor.html` showing the new active slot.
4. **2:45–4:00**: Trigger `force_unhealthy=true` dispatch -> show `503` rejection logs & unaffected live site.
5. **4:00–5:15**: Trigger `simulate_post_switch_failure=true` dispatch -> show post-switch rollback logs restoring the original ALB weights and `/version` returning to the stable slot.
