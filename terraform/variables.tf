variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "libremonitor"
}

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "timestream_database" {
  description = "Timestream database name"
  type        = string
  default     = "libremonitor_sensors"
}

variable "timestream_table" {
  description = "Timestream table name"
  type        = string
  default     = "readings"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "LibreMonitor"
    ManagedBy   = "Terraform"
    Environment = "dev"
  }
}
