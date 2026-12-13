# DeployShield IAM preparation

Historical IAM preparation notes. The stack was subsequently deployed with explicit paid-demo approval; see SETUP_PROGRESS.md and DEMO_RUNBOOK.md for current evidence.
The user's confirmed account is configured only in ignored terraform.tfvars.
The provider allowed_account_ids guard rejects a different account, and the
local profile is deployshield. CI should set aws_profile=null and use temporary
role credentials; do not put keys in Terraform or Git.

## Prepared roles

| Role suffix | Trusted service | Permissions |
|---|---|---|
| ec2 | EC2 | Read project artifacts and regional CodeDeploy installer; SSM core policy |
| codedeploy | CodeDeploy | AWSCodeDeployRole service policy |
| codebuild | CodeBuild | Project artifact read/write and project build logs |
| codepipeline | CodePipeline | Project artifacts, build, deployment and optional GitHub connection |

The EC2 role has a matching instance profile. No human user, password, access key,
AdministratorAccess attachment, bucket or paid compute resource is created here.
SSM access still requires network connectivity; permissions alone do not provide it.
AWS service-managed policies have service-required wildcard scopes and should be
reviewed before deployment. They are not a project-wide permissions boundary.

## Safe checks

From the repository root:

```powershell
./scripts/validate-terraform.ps1
```

This uses the official registry explicitly because the laptop's shared plugin
folder contains AWS 5.100.0 and hides the project's locked AWS 6.75.0 when Terraform
uses implicit installation settings. The script preserves the shared plugin
folder, committed lockfile and previous process CLI configuration. Init disables
the backend and never migrates state.

## Not yet ready for production

- Service roles are now deployed in the user account; no human IAM user/access keys were created.
- Current console login is root. Choose an existing restricted IAM/SSO identity
  before deploying; new users/keys/admin access require explicit approval.
- Human deployment permissions are separate from service roles. Never let EC2,
  CodeBuild or CodePipeline assume a human deployment identity.
- The deterministic artifact bucket/build/deployment names are a contract for
  future Terraform resources; those resources do not exist yet.
- GitHub source requires an authorized CodeConnection. Its ARN is optional/null
  until configured. GitHub app authorization must be completed by an authorized
  repository owner/collaborator; a token must not be pasted into Terraform.
- This baseline uses S3-managed encryption. If customer-managed KMS keys are added,
  add narrowly scoped encrypt/decrypt/data-key permissions and key policies.
- When launch templates and the blue/green deployment group are implemented,
  add CodeDeploy's required launch-template permissions and PassRole restricted
  to THIS EC2 role and ec2.amazonaws.com. Review AMI, subnet, SG, instance and
  launch-template ARNs before enabling instance launch permissions.
- HTTPS/TLS, production logging/monitoring and rollback remain later phases.

## Deployment boundary

IAM definitions currently share the existing networking Terraform root. An apply
would include networking too; never treat this as an IAM-only apply. Earlier local-only restriction was superseded by explicit paid deployment approval. No further
-target workaround, import or state migration is authorized by the local setup.
Before a future deployment, explicitly approve the account, state location,
resource list and cost. Keep teammate state out of this separate account.
The user's zero-bill requirement means paid ALB/NAT/EC2/pipeline services remain
unprovisioned unless account credits and costs are reviewed and approved.

References:
- https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-iam-instance-profile.html
- https://docs.aws.amazon.com/codedeploy/latest/userguide/getting-started-create-service-role.html
- https://docs.aws.amazon.com/codepipeline/latest/userguide/action-reference-CodeDeploy.html

