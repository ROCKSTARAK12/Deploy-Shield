# DeployShield account and IAM setup

The paid demo stack is deployed in the user-confirmed account ending 5966,
region ap-south-1. Provider allowed_account_ids rejects another account.
The actual account/profile/connection variables are in ignored terraform.tfvars.
Do not copy teammate state into this account or publish local state/credentials.

## Deployed service roles
- EC2 + instance profile: project artifact read, regional CodeDeploy installer, SSM core.
- CodeDeploy: AWSCodeDeployRole plus scoped launch-template RunInstances/CreateTags
  permissions and PassRole limited to the project EC2 role/ec2.amazonaws.com.
- CodeBuild: project artifacts and build logs; trust limited to project build ARN/account.
- CodePipeline: project artifacts, build, deployment and the authorized connection ARN.

No human IAM user, permanent access key or AdministratorAccess attachment created.
Current temporary console session is root, explicitly approved by user for demo;
restricted developer access remains a future production hardening task.
AWS managed service policies contain service-required wildcard resource scopes.

## Validation
Run ./scripts/validate-terraform.ps1 from the repository root. It explicitly uses
the official provider registry, avoiding the laptop's old implicit filesystem
mirror, and preserves the committed lockfile. Backend-disabled init and validate
pass. Validation does not prove effective runtime permissions.

## Current boundaries
- Actual rollout and automatic post-traffic rollback verified; see DEMO_RUNBOOK.md.
- GitHub connection is AVAILABLE but source cannot read the private repo branch;
  repository owner must review AWS Connector installation access.
- Human authentication and service roles are separate; do not let application
  services assume a human deployment identity.
- Demo uses SSE-S3; customer-managed KMS would require additional scoped key permissions.
- HTTP-only ALB, single NAT and one-instance baseline are demo tradeoffs.
- Paid resources and retained fleets remain running; user authorized paid provisioning.
  Cleanup must happen explicitly after the class demo. No cleanup is scheduled.
- IAM/network/compute/pipeline share one local Terraform state. Preserve it until
  teardown; review every future plan. No state migration/import was performed.

References:
- https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-service-role.html
- https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html
