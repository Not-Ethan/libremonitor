# LibreMonitor AWS IoT Core Infrastructure
# This is a scaffolding template - review and customize before deployment

terraform {
  required_version = ">= 1.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# IoT Thing Type
resource "aws_iot_thing_type" "sensor" {
  name = "${var.project_name}-sensor"

  properties {
    description           = "LibreMonitor manufacturing sensor"
    searchable_attributes = ["sensor_type", "location"]
  }
}

# IoT Policy
resource "aws_iot_policy" "sensor_policy" {
  name = "${var.project_name}-sensor-policy"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["iot:Connect"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:client/$${iot:Connection.Thing.ThingName}"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Publish"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/sensors/$${iot:Connection.Thing.ThingName}/*"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Subscribe"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topicfilter/commands/$${iot:Connection.Thing.ThingName}/*"
      },
      {
        Effect   = "Allow"
        Action   = ["iot:Receive"]
        Resource = "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/commands/$${iot:Connection.Thing.ThingName}/*"
      }
    ]
  })
}

# IoT Rule for data ingestion
resource "aws_iot_topic_rule" "sensor_data" {
  name        = "${replace(var.project_name, "-", "_")}_sensor_data"
  description = "Route sensor data to Timestream"
  enabled     = true
  sql         = "SELECT * FROM 'sensors/+/readings'"
  sql_version = "2016-03-23"

  # Store in Timestream (if using)
  timestream {
    database_name = var.timestream_database
    table_name    = var.timestream_table
    role_arn      = aws_iam_role.iot_timestream.arn

    dimension {
      name  = "sensor_id"
      value = "$${topic(2)}"
    }
  }

  # Error action
  error_action {
    cloudwatch_logs {
      log_group_name = aws_cloudwatch_log_group.iot_errors.name
      role_arn       = aws_iam_role.iot_cloudwatch.arn
    }
  }
}

# CloudWatch Log Group for errors
resource "aws_cloudwatch_log_group" "iot_errors" {
  name              = "/aws/iot/${var.project_name}/errors"
  retention_in_days = 30
}

# IAM Role for IoT to write to Timestream
resource "aws_iam_role" "iot_timestream" {
  name = "${var.project_name}-iot-timestream"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "iot.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

# IAM Role for IoT to write to CloudWatch
resource "aws_iam_role" "iot_cloudwatch" {
  name = "${var.project_name}-iot-cloudwatch"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "iot.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

data "aws_caller_identity" "current" {}
