resource "random_uuid" "lambda_layer_uuid" {}

module "analytics_reporting_lambda_layer" {
  source                   = "./modules/terraform-aws-lambda"
  create_layer             = true
  layer_name               = "${var.env}_redshift_routine_scheduler_lambda_layers"
  compatible_runtimes      = ["python3.12"]
  compatible_architectures = ["arm64"]
  artifacts_dir            = "${local.s3_bucket_layer_location}_redshift_routine_scheduler_lambda_layers"
  source_path = [
    {
      path             = "${path.root}/../lib"
      pip_requirements = "${path.root}/../requirements.txt"
      prefix_in_zip    = "python"
    }
  ]
  hash_extra = "random_uuid.lambda_layer_uuid.result"
  runtime    = "python3.12"
}

resource "aws_s3_object" "lambda_layer_s3_object" {
  key                    = module.analytics_reporting_lambda_layer.local_filename
  bucket                 = data.aws_s3_bucket.idp-connect-analytics-data-bucket.id
  source                 = module.analytics_reporting_lambda_layer.local_filename
  server_side_encryption = "AES256"
  storage_class          = "ONEZONE_IA"
  depends_on             = [module.analytics_reporting_lambda_layer]
}
