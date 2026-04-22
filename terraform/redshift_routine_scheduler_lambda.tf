module "packages_redshift_routine_scheduler_lambda" {
  source          = "./modules/terraform-aws-lambda"
  runtime         = "python3.12"
  create_function = false
  artifacts_dir   = "${local.s3_bucket_code_location}redshift_routine_scheduler"
  source_path = [
    {
      path          = "${path.module}/../src/redshift_routine_scheduler_lambda",
      prefix_in_zip = "redshift_routine_scheduler_lambda"
      patterns = [
        "!src/redshift_routine_scheduler_lambda/__pycache__/?.*",
      ]
    },
    {
      path          = "${path.module}/../src/common",
      prefix_in_zip = "common",
      patterns = [
        "!src/common/__pycache__/?.*",
      ]
    },
    {
      path          = "${path.module}/../src/service",
      prefix_in_zip = "service",
      patterns = [
        "!src/service/__pycache__/?.*",
      ]
    }
  ]
}

resource "aws_s3_object" "redshift_routine_scheduler_lambda_s3_object" {
  key                    = module.packages_redshift_routine_scheduler_lambda.local_filename
  bucket                 = data.aws_s3_bucket.idp-connect-analytics-data-bucket.id
  source                 = module.packages_redshift_routine_scheduler_lambda.local_filename
  server_side_encryption = "AES256"
  storage_class          = "ONEZONE_IA"
  depends_on             = [module.packages_redshift_routine_scheduler_lambda]
}

resource "aws_lambda_function" "idp_connect_redshift_routine_scheduler_lambda" {
  function_name                  = "${var.env}_idp_connect_analytics_redshift_routine_scheduler_lambda"
  description                    = "Redshift Routine Scheduler Lambda - triggers stored procedures on schedule"
  memory_size                    = "256"
  timeout                        = "180"
  handler                        = "redshift_routine_scheduler_lambda.idp_connect_redshift_routine_scheduler.main"
  runtime                        = "python3.12"
  architectures                  = ["arm64"]
  s3_bucket                      = data.aws_s3_bucket.idp-connect-analytics-data-bucket.id
  s3_key                         = aws_s3_object.redshift_routine_scheduler_lambda_s3_object.key
  role                           = aws_iam_role.idp_connect_analytics_redshift_routine_scheduler_lambda_role.arn
  layers                         = [module.analytics_reporting_lambda_layer.lambda_layer_arn]
  reserved_concurrent_executions = 10
  tags = {
    BusinessSystemOwner = var.BusinessSystemOwner
    ProjectName         = var.ProjectName
    ApplicationService  = var.ApplicationService
    Classification      = var.Classification
    Repository          = var.Repository
    Environment         = var.env
    BusinessUnit        = var.BusinessUnit
    Name                = "${var.env}_dataservices_${var.region}_idp_connect_analytics_redshift_routine_scheduler_lambda"
  }
  depends_on = [
    aws_cloudwatch_log_group.idp_connect_analytics_redshift_routine_scheduler_log_group
  ]

  environment {
    variables = {
      ENV    = var.env
      REGION = var.region
    }
  }
  vpc_config {
    subnet_ids = [
      data.aws_subnet.idp-connect-analytics-redshift-lambda-subnet-b.id,
      data.aws_subnet.idp-connect-analytics-redshift-lambda-subnet-a.id,
      data.aws_subnet.idp-connect-analytics-redshift-lambda-subnet-c.id
    ]
    security_group_ids = [data.aws_security_group.idp-connect-analytics-default-security-group.id]
  }
}

resource "aws_cloudwatch_log_group" "idp_connect_analytics_redshift_routine_scheduler_log_group" {
  name              = "/aws/lambda/${var.env}_idp_connect_analytics_redshift_routine_scheduler_lambda"
  retention_in_days = var.cloudwatch_retention_period
  tags = {
    BusinessSystemOwner = var.BusinessSystemOwner
    ProjectName         = var.ProjectName
    ApplicationService  = var.ApplicationService
    Classification      = var.Classification
    Repository          = var.Repository
    Environment         = var.env
    BusinessUnit        = var.BusinessUnit
    Name                = "/aws/lambda/${var.env}_dataservices_${var.region}_idp_connect_analytics_redshift_routine_scheduler_lambda"
  }
}

resource "aws_cloudwatch_event_rule" "redshift_routine_scheduler_lambda_invoke" {
  name                = "${var.env}_redshift_routine_scheduler_lambda_invoker"
  description         = "Scheduled trigger for Redshift routine scheduler"
  schedule_expression = var.cron_job_expr
  tags = {
    BusinessSystemOwner = var.BusinessSystemOwner
    ProjectName         = var.ProjectName
    ApplicationService  = var.ApplicationService
    Classification      = var.Classification
    Repository          = var.Repository
    Environment         = var.env
    BusinessUnit        = var.BusinessUnit
    Name                = "${var.env}_dataservices_${var.region}_redshift_routine_scheduler_lambda_invoker"
  }
}

resource "aws_cloudwatch_event_target" "redshift_routine_scheduler_lambda_invoke_target" {
  rule      = aws_cloudwatch_event_rule.redshift_routine_scheduler_lambda_invoke.name
  target_id = "lambda"
  arn       = aws_lambda_function.idp_connect_redshift_routine_scheduler_lambda.arn
}

resource "aws_lambda_permission" "redshift_routine_scheduler_lambda_permission" {
  statement_id  = "AllowExecutionFromCloudWatch"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.idp_connect_redshift_routine_scheduler_lambda.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.redshift_routine_scheduler_lambda_invoke.arn
  depends_on    = [aws_lambda_function.idp_connect_redshift_routine_scheduler_lambda]
}
