# DeployShield Project Report

## 1. Title & Objective
**Project Name:** DeployShield  
**Application Name:** ShopShield  
**Title:** Blue-Green CI/CD Pipeline for a Highly Available E-Commerce Web Application on AWS

The objective of DeployShield is to eliminate deployment downtime and risky in-place server updates for an e-commerce web application by automating build verification, security auditing, immutable artifact packaging, standby deployment, health validation, atomic load-balancer traffic switching, and automatic rollback on AWS.

## 2. Business Problem & Proposed Solution
In online retail, pushing updates directly onto live web servers risks dropped customer sessions, unstyled or broken pages, and slow manual recovery if a defect slips into production.

DeployShield resolves this by running **two isolated, multi-AZ fleets** (**Blue** and **Green**) behind an AWS Application Load Balancer (ALB). New releases are tested in CI, packaged into immutable commit-keyed archives in Amazon S3, deployed onto the inactive standby fleet via AWS Systems Manager (SSM), validated locally and at the ALB target group level, and only then promoted by shifting ALB listener weights (`0 -> 100` and `100 -> 0`). If post-switch verification fails, the pipeline immediately restores the prior listener weights.

## 3. Architecture & AWS Account Adaptation
Due to an AWS Free account plan restriction (`SubscriptionRequiredException` on AWS CodeDeploy), the project replaces AWS CodeDeploy with a transparent, self-contained **GitHub Actions (OIDC) + Amazon S3 + AWS SSM + ALB** Blue-Green engine (`scripts/deploy.sh`), without upgrading the AWS account. Legacy `buildspec.yml`, `appspec.yml`, and CodeBuild/CodeDeploy IAM roles remain documented as inactive artifacts from the initial design.

## 4. Key Implemented Components
1. **ShopShield E-Commerce Application (`app/`)**: Node.js 22 + Express 5 + Helmet 9 storefront with 6 electronics products, search, category filters, price sorting, `localStorage` bag persistence, simulated checkout, `SAVE10` 10% coupon feature flag in `v2.0.0`, and `/monitor.html` live telemetry dashboard.
2. **Automated Testing & Auditing (`app/tests/server.test.js`)**: 11 Jest + Supertest cases and `npm audit --omit=dev --audit-level=high`.
3. **Terraform Infrastructure (`infrastructure/`)**: VPC, 2 public/2 private subnets across `ap-south-1a`/`ap-south-1b`, IGW, NAT Gateway, strict ALB/App Security Groups, IMDSv2-enforced Launch Template, Blue & Green ASGs (4 `t3.micro` instances total), Blue & Green Target Groups, weighted ALB HTTP listener, encrypted versioned S3 artifact bucket, GitHub OIDC provider & scoped IAM role, and CloudWatch dashboard/alarms (`DeployShield-Production`).
4. **Bidirectional Blue-Green Engine (`scripts/deploy.sh`) & CI/CD (`.github/workflows/deploy.yml`)**: Automated Blue↔Green detection, IMDSv2 metadata injection, atomic directory swaps, pre-switch `503` rejection, and post-switch automatic rollback.
5. **Load Testing & Observability (`load-tests/blue-green-test.js`)**: `Grafana k6` load testing verifying `0 / 17,970` failed requests (`32.22 ms` avg, `40.94 ms` p95) during an active `Green v1 -> Blue v2` cutover.

## 5. Known Limitations & Future Roadmap
- **HTTP-Only Demo Endpoint**: Uses port 80 without an ACM certificate/custom domain (Helmet `upgradeInsecureRequests` and HSTS disabled for demo compatibility; HTTPS required for real production).
- **Static ASG Capacity**: Blue and Green ASGs maintain desired capacity (`2`) for multi-AZ availability, without dynamic target-tracking scaling policies.
- **ASG Instance Boot Recovery**: `user-data.sh` boots `bootstrap.js` on newly launched instances; restoring from `s3://.../releases/latest-<env>.json` at boot is planned for future Launch Template updates.
- **No Database**: Uses static catalogue + browser `localStorage` to avoid unnecessary RDS costs in the demo account.
