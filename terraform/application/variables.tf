variable "aws_region" {
  description = "AWS region for application infrastructure"
  type        = string
  default     = "us-east-1"
}
variable "image_tag" {
  description = "Docker image tag to deploy"
  type        = string
}
variable "desired_count" {
  description = "Number of ECS tasks to run"
  type        = number
  default     = 1
}
