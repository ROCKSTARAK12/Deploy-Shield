
# ==================================================
# DeployShield - CI/CD Infrastructure
# ==================================================

data "aws_caller_identity" "current" {}

# ==================================================
# 1. S3 Artifact Storage
# ==================================================

resource "aws_s3_bucket" "artifacts" {
  bucket        = "${var.project_name}-artifacts-${data.aws_caller_identity.current.account_id}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "artifacts" {
  bucket                  = aws_s3_bucket.artifacts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# ==================================================
# 2. EC2 Artifact Access Permissions
# ==================================================

resource "aws_iam_role_policy" "ec2_artifacts" {
  name = "deployshield-artifact-read"
  role = aws_iam_role.ec2.name

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "s3:GetObject",
          "s3:GetObjectVersion"
        ]

        Resource = "${aws_s3_bucket.artifacts.arn}/*"
      },
      {
        Effect = "Allow"

        Action = [
          "s3:ListBucket",
          "s3:GetBucketLocation"
        ]

        Resource = aws_s3_bucket.artifacts.arn
      }
    ]
  })
}

# ==================================================
# 3. GitHub Connection
# ==================================================

resource "aws_codestarconnections_connection" "github" {
  name          = "deployshield-github"
  provider_type = "GitHub"
}

# ==================================================
# 4. CodeBuild IAM Role
# ==================================================

resource "aws_iam_role" "codebuild" {
  name = "deployshield-codebuild-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "codebuild.amazonaws.com"
      }

      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "codebuild" {
  name = "deployshield-codebuild-policy"
  role = aws_iam_role.codebuild.name

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]

        Resource = "arn:aws:logs:${var.aws_region}:${data.aws_caller_identity.current.account_id}:log-group:/aws/codebuild/deployshield-build*"
      },
      {
        Effect = "Allow"

        Action = [
          "s3:GetObject",
          "s3:GetObjectVersion",
          "s3:PutObject",
          "s3:GetBucketLocation",
          "s3:GetBucketAcl"
        ]

        Resource = [
          aws_s3_bucket.artifacts.arn,
          "${aws_s3_bucket.artifacts.arn}/*"
        ]
      }
    ]
  })
}

# ==================================================
# 5. CodeBuild Project
# ==================================================

resource "aws_codebuild_project" "app" {
  name          = "deployshield-build"
  service_role  = aws_iam_role.codebuild.arn
  build_timeout = 15

  artifacts {
    type = "CODEPIPELINE"
  }

  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "aws/codebuild/standard:7.0"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"
    privileged_mode             = false
  }

  source {
    type      = "CODEPIPELINE"
    buildspec = "buildspec.yml"
  }

  depends_on = [
    aws_iam_role_policy.codebuild
  ]
}

# ==================================================
# 6. CodeDeploy Application
# ==================================================



# ==================================================
# 7. Initial Blue Deployment Group
# ==================================================



# ==================================================
# 8. CodePipeline IAM Role
# ==================================================

resource "aws_iam_role" "pipeline" {
  name = "deployshield-pipeline-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [{
      Effect = "Allow"

      Principal = {
        Service = "codepipeline.amazonaws.com"
      }

      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "pipeline" {
  name = "deployshield-pipeline-policy"
  role = aws_iam_role.pipeline.name

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "s3:GetObject",
          "s3:GetObjectVersion",
          "s3:PutObject",
          "s3:GetBucketVersioning",
          "s3:GetBucketLocation",
          "s3:GetBucketAcl"
        ]

        Resource = [
          aws_s3_bucket.artifacts.arn,
          "${aws_s3_bucket.artifacts.arn}/*"
        ]
      },
      {
        Effect = "Allow"

        Action = [
          "codestar-connections:UseConnection",
          "codeconnections:UseConnection"
        ]

        Resource = aws_codestarconnections_connection.github.arn
      },
      {
        Effect = "Allow"

        Action = [
          "codebuild:StartBuild",
          "codebuild:BatchGetBuilds"
        ]

        Resource = aws_codebuild_project.app.arn
      },
      {
        Effect = "Allow"

        Action = [
          "codedeploy:CreateDeployment",
          "codedeploy:GetDeployment",
          "codedeploy:GetApplication",
          "codedeploy:GetApplicationRevision",
          "codedeploy:RegisterApplicationRevision",
          "codedeploy:GetDeploymentConfig"
        ]

        Resource = "*"
      }
    ]
  })
}

# ==================================================
# 9. CodePipeline
# ==================================================



# ==================================================
# 10. Terraform Outputs
# ==================================================

output "artifact_bucket" {
  value = aws_s3_bucket.artifacts.bucket
}

output "github_connection_arn" {
  value = aws_codestarconnections_connection.github.arn
}



output "codebuild_project_name" {
  value = aws_codebuild_project.app.name
}




