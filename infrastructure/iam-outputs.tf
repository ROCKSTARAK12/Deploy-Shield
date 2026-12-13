output "service_role_arns" {
  description = "Service roles for subsequent compute and CI/CD configuration."
  value       = { for service, role in aws_iam_role.service : service => role.arn }
}

output "app_instance_profile_name" {
  value = aws_iam_instance_profile.app.name
}

output "planned_artifact_bucket_name" {
  description = "Naming contract only; this IAM phase does not create the S3 bucket."
  value       = local.artifact_bucket
}
