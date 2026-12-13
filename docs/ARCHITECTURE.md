# DeployShield Architecture

## Overview

DeployShield implements a **Blue-Green CI/CD architecture** on AWS for **ShopShield**, a Node.js/Express e-commerce application. Instead of upgrading the AWS account to enable AWS CodeDeploy (which returns `SubscriptionRequiredException` on the current AWS Free account plan), DeployShield implements genuine Blue-Green deployment using **GitHub Actions (OIDC)**, **Amazon S3**, **AWS Systems Manager (SSM)**, **EC2 Auto Scaling Groups**, and **Application Load Balancer (ALB) weighted target groups**.

## Architecture Diagram

```mermaid
flowchart LR
    Dev[Developer Push to main] --> GHA[GitHub Actions Runner]
    GHA --> Test[npm ci / Jest + Supertest / npm audit]
    Test --> OIDC[GitHub OIDC -> STS AssumeRoleWithWebIdentity]
    OIDC --> S3[(Amazon S3 Artifact Bucket)]
    OIDC --> SSM[AWS SSM Run Command]
    S3 --> BlueEC2[Blue ASG: 2x EC2 in Private Subnets]
    S3 --> GreenEC2[Green ASG: 2x EC2 in Private Subnets]
    SSM --> BlueEC2
    SSM --> GreenEC2
    BlueEC2 --> BlueTG[Blue Target Group]
    GreenEC2 --> GreenTG[Green Target Group]
    User[Customer Browser / k6] --> ALB[Public ALB Port 80]
    ALB -->|Weighted Routing 100% / 0%| BlueTG
    ALB -->|Weighted Routing 0% / 100%| GreenTG
    ALB --> CW[CloudWatch Dashboard & Alarms]
```

## Network & Security Topology

- **VPC**: `10.0.0.0/16` (`vpc-08e8435bd04391f4e`) across `ap-south-1a` and `ap-south-1b`.
- **Public Subnets**: `10.0.1.0/24` (`subnet-0dac7aba08896cdaf`) and `10.0.2.0/24` (`subnet-029e6a4a6c9084470`) host the public Application Load Balancer and NAT Gateway (`nat-0a8cf87eb3e9e8f2f`).
- **Private Subnets**: `10.0.11.0/24` (`subnet-098039311e002a8cf`) and `10.0.12.0/24` (`subnet-045af737717e99896`) host all 4 EC2 application instances with `associate_public_ip_address = false` and no SSH ingress.
- **Security Groups**:
  - `deployshield-alb-sg`: allows inbound TCP 80 from `0.0.0.0/0`; outbound TCP 3000 only to `deployshield-app-sg`.
  - `deployshield-app-sg`: allows inbound TCP 3000 only from `deployshield-alb-sg`; outbound TCP 443 to `0.0.0.0/0` (via NAT Gateway) for AWS SSM, S3 artifact downloads, and `npm ci`.
- **Instance Hardening**:
  - IMDSv2 strictly required (`http_tokens = "required"`, `http_put_response_hop_limit = 1`).
  - Root EBS volumes (8 GB `gp3`) encrypted at rest.
  - No SSH keys or bastion hosts; all remote operations run over AWS Systems Manager Session/Run Command.

## Blue-Green Environment Isolation

- **Blue Fleet**: `deployshield-blue-asg` (2 `t3.micro` instances across 2 AZs) registered with `deployshield-tg`.
- **Green Fleet**: `deployshield-green-asg` (2 `t3.micro` instances across 2 AZs) registered with `deployshield-green-tg`.
- **ALB Listener (`HTTP :80`)**: Uses `forward` action with weighted `TargetGroups`. At steady state, one target group holds weight `100` (active) and the other holds weight `0` (standby).
- **Bidirectional Switching**: `scripts/deploy.sh` inspects live listener weights before every deployment, selects the weight-`0` environment as the deployment target, validates every standby instance on `127.0.0.1:3000`, confirms ALB target health, switches weights (`100 -> 0` and `0 -> 100`), and verifies the public ALB before finishing.

## Application Feature Decoupling

Feature availability (such as the `SAVE10` 10% checkout coupon introduced in `v2.0.0`) is controlled by `release.json` (`features.coupon` and `version`) rather than environment color (`blue` vs `green`). Runtime environment identity (`DEPLOY_ENV=blue|green`), instance ID, AZ, and Git commit are injected into `/etc/deployshield.env` per deployment and served via `/version` and `/api/info`.

## Retained Legacy AWS-Native Files

`buildspec.yml`, `appspec.yml`, and the unused `deployshield-build` CodeBuild project / CodeStar connection / CodeDeploy IAM role remain in the repository and Terraform configuration from an earlier AWS-native pipeline design. They are **not** executed by the active GitHub Actions + SSM pipeline because AWS CodeDeploy is unavailable (`SubscriptionRequiredException`) under the current AWS Free account plan.
