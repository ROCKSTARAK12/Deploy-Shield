# Service identities only. This configuration does not create a human IAM user.
# The artifact bucket, build project and deployment group are future resources;
# their deterministic names keep permissions scoped without provisioning them.
data "aws_partition" "current" {}

locals {
  service_prefix      = "${var.project_name}-${var.environment}"
  artifact_bucket     = "${local.service_prefix}-artifacts-${var.expected_account_id}-${var.aws_region}"
  artifact_bucket_arn = "arn:${data.aws_partition.current.partition}:s3:::${local.artifact_bucket}"
  codebuild_arn       = "arn:${data.aws_partition.current.partition}:codebuild:${var.aws_region}:${var.expected_account_id}:project/${local.service_prefix}"
  build_log_arn       = "arn:${data.aws_partition.current.partition}:logs:${var.aws_region}:${var.expected_account_id}:log-group:/aws/codebuild/${local.service_prefix}"
  deploy_application  = "arn:${data.aws_partition.current.partition}:codedeploy:${var.aws_region}:${var.expected_account_id}:application:${local.service_prefix}"
  deploy_group        = "arn:${data.aws_partition.current.partition}:codedeploy:${var.aws_region}:${var.expected_account_id}:deploymentgroup:${local.service_prefix}/${local.service_prefix}"
  service_principals = {
    ec2          = "ec2.amazonaws.com"
    codedeploy   = "codedeploy.amazonaws.com"
    codebuild    = "codebuild.amazonaws.com"
    codepipeline = "codepipeline.amazonaws.com"
  }
}

data "aws_iam_policy_document" "service_trust" {
  for_each = local.service_principals
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = [each.value]
    }
    # EC2 and CodeDeploy use their documented service trust. Build/pipeline
    # additionally restrict the caller to this account.
    dynamic "condition" {
      for_each = contains(["codebuild", "codepipeline"], each.key) ? [1] : []
      content {
        test     = "StringEquals"
        variable = "aws:SourceAccount"
        values   = [var.expected_account_id]
      }
    }
    dynamic "condition" {
      for_each = each.key == "codebuild" ? [1] : []
      content {
        test     = "ArnEquals"
        variable = "aws:SourceArn"
        values   = [local.codebuild_arn]
      }
    }
  }
}

resource "aws_iam_role" "service" {
  for_each           = local.service_principals
  name               = "${local.service_prefix}-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.service_trust[each.key].json
  description        = "DeployShield ${each.key} service role; no human access"
}

resource "aws_iam_instance_profile" "app" {
  name = "${local.service_prefix}-app"
  role = aws_iam_role.service["ec2"].name
}

data "aws_iam_policy_document" "ec2_artifacts" {
  statement {
    sid       = "ReadDeploymentArtifacts"
    actions   = ["s3:GetObject", "s3:GetObjectVersion"]
    resources = ["${local.artifact_bucket_arn}/*"]
  }
  statement {
    sid       = "InspectArtifactBucket"
    actions   = ["s3:GetBucketLocation", "s3:ListBucket"]
    resources = [local.artifact_bucket_arn]
  }
  statement {
    sid       = "ReadRegionalCodeDeployInstaller"
    actions   = ["s3:GetObject"]
    resources = ["arn:${data.aws_partition.current.partition}:s3:::aws-codedeploy-${var.aws_region}/latest/*"]
  }
}

resource "aws_iam_role_policy" "ec2_artifacts" {
  name   = "deployment-artifact-read"
  role   = aws_iam_role.service["ec2"].id
  policy = data.aws_iam_policy_document.ec2_artifacts.json
}

# AWS-documented service policies; these contain service-required wildcard
# resources. They do NOT grant AdministratorAccess. Review before deployment.
resource "aws_iam_role_policy_attachment" "ec2_ssm" {
  role       = aws_iam_role.service["ec2"].name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy_attachment" "codedeploy" {
  role       = aws_iam_role.service["codedeploy"].name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/service-role/AWSCodeDeployRole"
}

data "aws_iam_policy_document" "build_artifacts" {
  statement {
    actions   = ["s3:GetBucketLocation", "s3:GetBucketAcl", "s3:ListBucket"]
    resources = [local.artifact_bucket_arn]
  }
  statement {
    actions   = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject"]
    resources = ["${local.artifact_bucket_arn}/*"]
  }
  statement {
    actions   = ["logs:CreateLogGroup"]
    resources = ["${local.build_log_arn}:*"]
  }
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${local.build_log_arn}:*"]
  }
}

resource "aws_iam_role_policy" "codebuild" {
  name   = "build-artifacts-and-logs"
  role   = aws_iam_role.service["codebuild"].id
  policy = data.aws_iam_policy_document.build_artifacts.json
}

data "aws_iam_policy_document" "pipeline" {
  statement {
    actions   = ["s3:GetBucketLocation", "s3:GetBucketVersioning", "s3:GetBucketAcl"]
    resources = [local.artifact_bucket_arn]
  }
  statement {
    actions   = ["s3:GetObject", "s3:GetObjectVersion", "s3:PutObject"]
    resources = ["${local.artifact_bucket_arn}/*"]
  }
  statement {
    actions   = ["codebuild:StartBuild", "codebuild:BatchGetBuilds"]
    resources = [local.codebuild_arn]
  }
  statement {
    actions   = ["codedeploy:GetApplication", "codedeploy:GetApplicationRevision", "codedeploy:RegisterApplicationRevision", "codedeploy:ListDeploymentGroups"]
    resources = [local.deploy_application]
  }
  statement {
    actions   = ["codedeploy:CreateDeployment", "codedeploy:GetDeployment", "codedeploy:GetDeploymentGroup", "codedeploy:ListDeployments"]
    resources = [local.deploy_group]
  }
  statement {
    actions   = ["codedeploy:GetDeploymentConfig"]
    resources = ["arn:${data.aws_partition.current.partition}:codedeploy:${var.aws_region}:${var.expected_account_id}:deploymentconfig:CodeDeployDefault.*"]
  }
  dynamic "statement" {
    for_each = var.github_connection_arn == null ? [] : [var.github_connection_arn]
    content {
      actions   = ["codeconnections:UseConnection", "codestar-connections:UseConnection"]
      resources = [statement.value]
    }
  }
}

resource "aws_iam_role_policy" "codepipeline" {
  name   = "project-pipeline"
  role   = aws_iam_role.service["codepipeline"].id
  policy = data.aws_iam_policy_document.pipeline.json
}
