output "iot_endpoint" {
  description = "AWS IoT Core endpoint"
  value       = data.aws_iot_endpoint.current.endpoint_address
}

output "iot_policy_arn" {
  description = "ARN of the IoT policy for sensors"
  value       = aws_iot_policy.sensor_policy.arn
}

output "iot_thing_type_arn" {
  description = "ARN of the IoT thing type"
  value       = aws_iot_thing_type.sensor.arn
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group for IoT errors"
  value       = aws_cloudwatch_log_group.iot_errors.name
}

data "aws_iot_endpoint" "current" {
  endpoint_type = "iot:Data-ATS"
}
