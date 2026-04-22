provider "aws" {
  access_key = var.access_key
  secret_key = var.secret_key
  region     = var.region
  default_tags {
    tags = {
      ProjectName        = var.ProjectName
      ApplicationService = var.ApplicationService
      Classification     = var.Classification
      Repository         = var.Repository
    }
  }
}

terraform {
  required_providers {
    aws = {
      version = ">= 3.68.0"
    }
  }
  required_version = ">= 0.12"
}
