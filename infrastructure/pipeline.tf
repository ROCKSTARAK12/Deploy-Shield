resource "aws_s3_bucket" "artifacts" {
  bucket        = local.artifact_bucket
  force_destroy = false
}
resource "aws_s3_bucket_versioning" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_public_access_block" "artifacts" {
  bucket                  = aws_s3_bucket.artifacts.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_server_side_encryption_configuration" "artifacts" {
  bucket = aws_s3_bucket.artifacts.id
  rule {
    apply_server_side_encryption_by_default { sse_algorithm = "AES256" }
  }
}
resource "aws_s3_bucket_policy" "tls" {
  bucket = aws_s3_bucket.artifacts.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect    = "Deny", Principal = "*", Action = "s3:*",
    Resource  = [aws_s3_bucket.artifacts.arn, "${aws_s3_bucket.artifacts.arn}/*"],
    Condition = { Bool = { "aws:SecureTransport" = "false" } }
  }] })
}
resource "aws_cloudwatch_log_group" "build" {
  name              = "/aws/codebuild/${local.service_prefix}"
  retention_in_days = 3
}
resource "aws_codebuild_project" "app" {
  name          = local.service_prefix
  service_role  = aws_iam_role.service["codebuild"].arn
  build_timeout = 15
  artifacts { type = "CODEPIPELINE" }
  source { type = "CODEPIPELINE" }
  environment {
    compute_type    = "BUILD_GENERAL1_SMALL"
    image           = "aws/codebuild/standard:7.0"
    type            = "LINUX_CONTAINER"
    privileged_mode = false
  }
  logs_config {
    cloudwatch_logs { group_name = aws_cloudwatch_log_group.build.name }
  }
  depends_on = [aws_iam_role_policy.codebuild]
}
resource "aws_codedeploy_app" "app" {
  name             = local.service_prefix
  compute_platform = "Server"
}
resource "aws_codedeploy_deployment_group" "app" {
  app_name               = aws_codedeploy_app.app.name
  deployment_group_name  = local.service_prefix
  service_role_arn       = aws_iam_role.service["codedeploy"].arn
  deployment_config_name = "CodeDeployDefault.AllAtOnce"
  autoscaling_groups     = [aws_autoscaling_group.blue.name]
  deployment_style {
    deployment_option = "WITH_TRAFFIC_CONTROL"
    deployment_type   = "BLUE_GREEN"
  }
  blue_green_deployment_config {
    deployment_ready_option { action_on_timeout = "CONTINUE_DEPLOYMENT" }
    green_fleet_provisioning_option { action = "COPY_AUTO_SCALING_GROUP" }
    terminate_blue_instances_on_deployment_success {
      action = "KEEP_ALIVE"
    }
  }
  load_balancer_info {
    target_group_info { name = aws_lb_target_group.app.name }
  }
  auto_rollback_configuration {
    enabled = true
    events  = ["DEPLOYMENT_FAILURE", "DEPLOYMENT_STOP_ON_ALARM"]
  }
  alarm_configuration {
    enabled                   = true
    alarms                    = [aws_cloudwatch_metric_alarm.target_5xx.alarm_name]
    ignore_poll_alarm_failure = false
  }
  lifecycle { ignore_changes = [autoscaling_groups] }
  depends_on = [aws_iam_role_policy_attachment.codedeploy, aws_iam_role_policy.codedeploy_launch]
}
resource "aws_cloudwatch_metric_alarm" "target_5xx" {
  alarm_name          = "${local.service_prefix}-target-5xx"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HTTPCode_Target_5XX_Count"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = 1
  period              = 60
  statistic           = "Sum"
  threshold           = 5
  treat_missing_data  = "notBreaching"
  dimensions          = { LoadBalancer = aws_lb.app.arn_suffix, TargetGroup = aws_lb_target_group.app.arn_suffix }
}
resource "aws_codeconnections_connection" "github" {
  name          = "${var.project_name}-github"
  provider_type = "GitHub"
}
resource "aws_codepipeline" "app" {
  name           = local.service_prefix
  role_arn       = aws_iam_role.service["codepipeline"].arn
  pipeline_type  = "V2"
  execution_mode = "QUEUED"
  artifact_store {
    location = aws_s3_bucket.artifacts.bucket
    type     = "S3"
  }
  stage {
    name = "Source"
    action {
      name             = "Source"
      category         = "Source"
      owner            = "AWS"
      provider         = var.github_connection_arn == null ? "S3" : "CodeStarSourceConnection"
      version          = "1"
      output_artifacts = ["SourceArtifact"]
      configuration = var.github_connection_arn == null ? {
        S3Bucket             = aws_s3_bucket.artifacts.bucket
        S3ObjectKey          = "source/latest.zip"
        PollForSourceChanges = "false"
        } : {
        ConnectionArn    = var.github_connection_arn
        FullRepositoryId = "ROCKSTARAK12/Deploy-Shield"
        BranchName       = var.github_branch
        DetectChanges    = "true"
      }
    }
  }
  stage {
    name = "BuildAndTest"
    action {
      name             = "JestAndPackage"
      category         = "Build"
      owner            = "AWS"
      provider         = "CodeBuild"
      version          = "1"
      input_artifacts  = ["SourceArtifact"]
      output_artifacts = ["BuildArtifact"]
      configuration    = { ProjectName = aws_codebuild_project.app.name }
    }
  }
  stage {
    name = "BlueGreenDeploy"
    action {
      name            = "CodeDeploy"
      category        = "Deploy"
      owner           = "AWS"
      provider        = "CodeDeploy"
      version         = "1"
      input_artifacts = ["BuildArtifact"]
      configuration = {
        ApplicationName     = aws_codedeploy_app.app.name
        DeploymentGroupName = aws_codedeploy_deployment_group.app.deployment_group_name
      }
    }
  }
  depends_on = [aws_iam_role_policy.codepipeline, aws_s3_bucket_versioning.artifacts]
}
variable "github_branch" { default = "codex/demo-blue-green" }
output "github_connection_arn" { value = aws_codeconnections_connection.github.arn }
output "pipeline_name" { value = aws_codepipeline.app.name }
output "deployment_application" { value = aws_codedeploy_app.app.name }
