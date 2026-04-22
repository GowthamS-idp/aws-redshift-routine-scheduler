variable "access_key" {
  description = "access key"
  type        = string
}

variable "secret_key" {
  description = "secret key"
  type        = string
}

variable "region" {
  description = "region"
  type        = string
}

variable "account_id" {
  description = "account id"
  type        = string
}

variable "env" {
  description = "environment"
  type        = string
}

variable "BusinessSystemOwner" {
  description = "BusinessOwner"
  default     = "Data Services"
  type        = string
}

variable "ProjectName" {
  description = "Project name"
  default     = "global-data-services-reporting"
  type        = string
}

variable "Repository" {
  description = "repository name"
  default     = "aws-redshift-routine-scheduler"
  type        = string
}

variable "ApplicationService" {
  description = "ApplicationService"
  default     = "SS Microservice: Data Services"
  type        = string
}

variable "BusinessUnit" {
  description = "BusinessUnit"
  default     = "IDPConnectDataServices"
  type        = string
}

variable "Product" {
  description = "Product"
  default     = "AWSAnalytics"
  type        = string
}

variable "DataSensitivity" {
  description = "DataSensitivity"
  default     = "No"
  type        = string
}

variable "subnet_env" {
  description = "Subnet environment"
  default     = "No"
  type        = string
}

variable "Environment" {
  description = "Environment"
  default     = "dev"
  type        = string
}

variable "kms_id" {
  description = "Kms id definition"
  type        = string
}

variable "projectgroup" {
  description = "projectgroup"
  type        = string
}

variable "Classification" {
  description = "Classification"
  type        = string
  default     = "unclassified"
}

variable "application_name" {
  description = "application name"
  type        = string
}

locals {
  s3_bucket_code_location  = "builds/${var.application_name}/redshift_routine_scheduler/python/lambda/"
  s3_bucket_layer_location = "builds/${var.application_name}/redshift_routine_scheduler_lambda/python/layer/"
}

variable "cron_job_expr" {
  type = string
}

variable "redshift_host_name" {
  description = "Host name"
  type        = string
}

variable "redshift_database_name" {
  description = "Red shift Data base name"
  type        = string
}

variable "redshift_username" {
  description = "DB User Name"
  type        = string
}

variable "redshift_password" {
  description = "DB Password"
  type        = string
}

variable "redshift_port" {
  description = "DB Port Number"
  type        = string
}

variable "cloudwatch_retention_period" {
  description = "Cloudwatch Retention period"
  type        = string
  default     = "7"
}
