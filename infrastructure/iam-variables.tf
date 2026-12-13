variable "aws_profile" {
  description = "Local temporary-credential profile. Set null when CI supplies credentials."
  type        = string
  default     = "deployshield"
  nullable    = true
}

variable "expected_account_id" {
  description = "Explicit deployment account guard; never use a teammate account ID by accident."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "expected_account_id must be the confirmed 12-digit AWS account ID."
  }
}

variable "github_connection_arn" {
  description = "Existing authorized GitHub CodeConnection ARN; null until connected. No PATs."
  type        = string
  default     = null
  nullable    = true
  validation {
    condition     = var.github_connection_arn == null ? true : can(regex("^arn:[^:]+:(codeconnections|codestar-connections):[^:]+:[0-9]{12}:connection/.+$", var.github_connection_arn))
    error_message = "Use a CodeConnections/CodeStar Connections ARN, not a token or URL."
  }
}
