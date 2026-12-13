output "vpc_id" {
  description = "Created VPC ID"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = aws_subnet.private[*].id
}

output "availability_zones" {
  description = "Selected Availability Zones"
  value       = aws_subnet.public[*].availability_zone
}

output "alb_security_group_id" {
  description = "Load balancer security group ID"
  value       = aws_security_group.alb.id
}

output "app_security_group_id" {
  description = "Application security group ID"
  value       = aws_security_group.app.id
}
output "ec2_role_name" {
  description = "EC2 IAM role name"
  value       = aws_iam_role.ec2.name
}

output "ec2_instance_profile_name" {
  description = "EC2 instance profile name"
  value       = aws_iam_instance_profile.ec2.name
}

output "codedeploy_role_arn" {
  description = "CodeDeploy service role ARN"
  value       = aws_iam_role.codedeploy.arn
}

output "load_balancer_dns" {
  description = "Application Load Balancer DNS"
  value       = aws_lb.main.dns_name
}

output "application_url" {
  description = "DeployShield application URL"
  value       = "http://${aws_lb.main.dns_name}"
}

output "target_group_name" {
  description = "Application target group name"
  value       = aws_lb_target_group.app.name
}

output "target_group_arn" {
  description = "Application target group ARN"
  value       = aws_lb_target_group.app.arn
}

output "autoscaling_group_name" {
  description = "Initial Blue Auto Scaling Group"
  value       = aws_autoscaling_group.blue.name
}

output "launch_template_id" {
  description = "EC2 Launch Template ID"
  value       = aws_launch_template.app.id
}

output "nat_gateway_id" {
  description = "NAT Gateway ID"
  value       = aws_nat_gateway.main.id
}
