variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "project" {
  default = "shop-inventory"
}

variable "jenkins_public_cidr" {
  description = "Jenkins EC2 Elastic IP with /32"
  type        = string
}

variable "db_instance_class" {
  default = "db.t3.micro"
}
