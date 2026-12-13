# DeployShield AWS Cost & Cleanup Guide

> **Important:** Do **not** run cleanup commands before completing your college demonstration and viva.

## 1. Cost Implications of Running Resources

While the project runs within AWS Free account promotional credits, the following active resources incur ongoing hourly or usage charges:

| Resource | Cost Driver | Notes |
|---|---|---|
| **NAT Gateway** (`nat-0a8cf87eb3e9e8f2f`) + EIP | Hourly charge + per-GB data processing | Typically the largest fixed hourly cost in a VPC. |
| **Application Load Balancer** (`deployshield-alb`) | Hourly LCU / ALB uptime charge | Runs continuously while provisioned. |
| **4x EC2 `t3.micro` instances** (2 Blue + 2 Green) | Hourly compute + 4x 8 GB `gp3` EBS volumes | 4 instances run concurrently for zero-downtime standby readiness. |
| **Amazon S3** (`deployshield-artifacts-855203299893`) | Minimal storage (`< 1 MB`) + requests | Negligible cost for small release tarballs. |
| **CloudWatch Dashboard & Alarms** | Free tier covers up to 3 dashboards & 10 standard alarms | Minimal/zero cost at current scale. |
| **GitHub Actions + OIDC + AWS SSM** | Standard SSM Run Command is free for EC2; GitHub runner minutes | Free tier / public or included minutes. |

## 2. Safe Post-Demonstration Cleanup Procedure

After your demonstration and viva are finished, follow these steps to tear down all AWS resources cleanly:

### Step 1: Verify AWS Profile & Region
```powershell
cd "E:\DevOps\DeployShield"
$env:AWS_PROFILE = "deployshield"
$env:AWS_DEFAULT_REGION = "ap-south-1"
$env:TEMP = "E:\TerraformTemp"
$env:TMP = "E:\TerraformTemp"
aws sts get-caller-identity
```

### Step 2: Inspect Destruction Plan
```powershell
terraform -chdir=infrastructure plan -destroy
```
Verify that only DeployShield resources are listed.

### Step 3: Destroy Terraform-Managed Infrastructure
`aws_s3_bucket.artifacts` has `force_destroy = true`, so Terraform will empty and remove the versioned S3 bucket automatically alongside the ASGs, EC2 instances, ALB, NAT Gateway, VPC, IAM roles, OIDC provider, and CloudWatch resources.

```powershell
terraform -chdir=infrastructure destroy
```
Type `yes` when prompted.

### Step 4: Verify Zero Remaining Running Resources
```powershell
aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].InstanceId"
aws elbv2 describe-load-balancers --query "LoadBalancers[].LoadBalancerName"
aws natgateway describe-nat-gateways --filter "Name=state,Values=available" --query "NatGateways[].NatGatewayId"
```
(Or check EC2, Load Balancers, NAT Gateways, and Elastic IPs in the AWS Console in `ap-south-1` to confirm nothing remains billed.)

### Temporary Cost-Saving Option (Without Full Destroy)
If you ever want to pause compute costs temporarily while keeping the VPC/ALB/Terraform state:
- Set Blue and Green ASG `desired_capacity = 0` and `min_size = 0` (note: NAT Gateway and ALB still charge hourly until destroyed).
