terraform {
  required_version = ">= 1.6.0"

  backend "s3" {
    bucket       = "shop-inventory-tfstate-310792824232"
    key          = "shop-inventory/application/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.100"
    }
  }
}

provider "aws" {
  region = var.aws_region
}