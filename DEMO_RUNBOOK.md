# DeployShield teacher demo

Architecture: GitHub -> CodePipeline V2 -> CodeBuild/Jest -> CodeDeploy EC2
blue/green -> ALB -> private instances. IAM, NAT and CloudWatch support it.
Demo uses one t3.micro initially, two AZ subnets, one NAT, HTTP without a custom
certificate. It demonstrates deployment, not a production HA/security guarantee.

1. Show ALB dashboard, /health, /version and /api/info.
2. Show Terraform, tests and account guard.
3. Show pipeline Source / BuildAndTest / BlueGreenDeploy.
4. Show CodeBuild tests and CodeDeploy lifecycle events.
5. Observe blue -> green and replacement instance IDs.
6. Controlled unhealthy revision must fail health validation; verify actual
   rollback/deployment statuses and healthy ALB before claiming rollback works.

CodeDeploy KEEP_ALIVE intentionally retains previous fleets for class inspection.
Each deployment may create another fleet: do not run unlimited demos/retries.
Paid ALB/NAT/EC2/EBS/IP resources keep accruing charges even with laptop closed.
Do not manually stop ASG instances: Auto Scaling can replace them.

Feature branch: codex/demo-blue-green. Main branch is not changed.
S3 source is only a rehearsal fallback; GitHub mode requires AVAILABLE connection.
State is local/ignored and belongs to the user's own account, not teammate state.

## After demo: destructive cleanup, only when explicitly finished
```powershell
Set-Location E:\awsbluegreen
py -3.14 scripts/cleanup-demo.py
# Review inventory first; next commands delete demo data/resources.
py -3.14 scripts/cleanup-demo.py --execute
terraform '-chdir=infrastructure' plan -destroy
terraform '-chdir=infrastructure' destroy
```
The helper covers CodeDeploy-created cloned fleets outside Terraform state and
all S3 object versions/delete markers. Terraform destroy removes the remaining
ALB/NAT/EIP/VPC/IAM/pipeline stack. Verify project instances, volumes, public IPs,
clone ASGs and stack resources are gone; check Billing after delayed updates.
Cleanup is NOT scheduled or automatically executed while demo is still needed.

## Verified rehearsal evidence
- Live URL: http://deployshield-demo-977253469.ap-south-1.elb.amazonaws.com
- Blue-green deployment d-7IK2OG07M succeeded.
- Pre-traffic unhealthy revision d-LH6GJQZ6M rejected.
- Post-traffic failure d-9L36R507M triggered rollback d-Z5OXRPZ6M, which succeeded.
- GitHub Connector repository access remains the source-stage blocker; do not claim end-to-end GitHub pipeline success until resolved.

