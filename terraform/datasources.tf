data "aws_s3_bucket" "idp-connect-analytics-data-bucket" {
  bucket = "${var.env}-idp-connect-analytics-${var.region}-stats-bucket"
}

data "aws_subnet" "idp-connect-analytics-redshift-lambda-subnet-a" {
  tags = {
    Name = "${var.env}" == "prd" ? "Student Placement-${var.subnet_env}-Analytics-private-a" : "Analytics-${var.subnet_env}-private-a"
  }
}

data "aws_subnet" "idp-connect-analytics-redshift-lambda-subnet-b" {
  tags = {
    Name = "${var.env}" == "prd" ? "Student Placement-${var.subnet_env}-Analytics-private-b" : "Analytics-${var.subnet_env}-private-b"
  }
}

data "aws_subnet" "idp-connect-analytics-redshift-lambda-subnet-c" {
  tags = {
    Name = "${var.env}" == "prd" ? "Student Placement-${var.subnet_env}-Analytics-private-c" : "Analytics-${var.subnet_env}-private-c"
  }
}

data "aws_security_group" "idp-connect-analytics-default-security-group" {
  filter {
    name   = "group-name"
    values = ["${var.env}" == "prd" ? "${var.env}-idpconnect-analytics-ingestor-security-group" : "${var.env}-analytics-ingestor-security-group"]
  }
}
