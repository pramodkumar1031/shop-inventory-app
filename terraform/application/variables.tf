variable "aws_region" {
  default = "us-east-1"
}

variable "image_tag" {
  type = string
}

variable "desired_count" {
  default = 2
}
