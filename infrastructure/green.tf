
# Green Environment Target Group

resource "aws_lb_target_group" "green" {
  name        = "${var.project_name}-green-tg"
  port        = var.app_port
  protocol    = "HTTP"
  target_type = "instance"
  vpc_id      = aws_vpc.main.id

  deregistration_delay = 30

  health_check {
    enabled             = true
    path                = "/health"
    protocol            = "HTTP"
    port                = "traffic-port"
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 2
  }
}

# Green Auto Scaling Group

resource "aws_autoscaling_group" "green" {
  name = "${var.project_name}-green-asg"

  min_size         = 2
  max_size         = 4
  desired_capacity = 2

  vpc_zone_identifier = aws_subnet.private[*].id

  health_check_type         = "EC2"
  health_check_grace_period = 600

  wait_for_capacity_timeout = "15m"

  target_group_arns = [
    aws_lb_target_group.green.arn
  ]

  launch_template {
    id      = aws_launch_template.app.id
    version = tostring(aws_launch_template.app.latest_version)
  }

  tag {
    key                 = "Name"
    value               = "${var.project_name}-green"
    propagate_at_launch = true
  }

  tag {
    key                 = "Project"
    value               = var.project_name
    propagate_at_launch = true
  }

  tag {
    key                 = "DeploymentEnvironment"
    value               = "green"
    propagate_at_launch = true
  }

  depends_on = [
    aws_route.private_internet,
    aws_iam_role_policy.ec2_artifacts
  ]
}

# Green Environment Outputs

output "green_target_group_arn" {
  value = aws_lb_target_group.green.arn
}

output "green_autoscaling_group_name" {
  value = aws_autoscaling_group.green.name
}

output "listener_arn" {
  value = aws_lb_listener.http.arn
}
