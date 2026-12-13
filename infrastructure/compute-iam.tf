data "aws_iam_policy_document" "codedeploy_launch" {
  statement {
    actions   = ["iam:PassRole"]
    resources = [aws_iam_role.service["ec2"].arn]
    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["ec2.amazonaws.com"]
    }
  }
  statement {
    actions = ["ec2:RunInstances"]
    resources = [
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}::image/${data.aws_ssm_parameter.ami.value}",
      aws_launch_template.app.arn,
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:instance/*",
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:volume/*",
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:network-interface/*",
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:subnet/${aws_subnet.private[0].id}",
      "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:subnet/${aws_subnet.private[1].id}",
      aws_security_group.app.arn
    ]
  }
  statement {
    actions   = ["ec2:CreateTags"]
    resources = ["arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:instance/*", "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:volume/*", "arn:${data.aws_partition.current.partition}:ec2:${var.aws_region}:${var.expected_account_id}:network-interface/*"]
    condition {
      test     = "StringEquals"
      variable = "ec2:CreateAction"
      values   = ["RunInstances"]
    }
  }
}
resource "aws_iam_role_policy" "codedeploy_launch" {
  name   = "project-launch-template"
  role   = aws_iam_role.service["codedeploy"].id
  policy = data.aws_iam_policy_document.codedeploy_launch.json
}
