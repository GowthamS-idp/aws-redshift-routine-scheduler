# Creating AWS secret for Redshift database credentials
resource "aws_secretsmanager_secret" "redshift_routine_scheduler_secret_manager" {
  name                    = "${var.env}_redshift_routine_scheduler_secret_manager"
  description             = "Redshift DB details for routine scheduler"
  kms_key_id              = var.kms_id
  recovery_window_in_days = 0
  tags = {
    BusinessSystemOwner = var.BusinessSystemOwner
    ProjectName         = var.ProjectName
    ApplicationService  = var.ApplicationService
    Classification      = var.Classification
    Repository          = var.Repository
    Environment         = var.env
    BusinessUnit        = var.BusinessUnit
  }
}

resource "aws_secretsmanager_secret_version" "redshift_routine_scheduler_secret_version" {
  secret_id = aws_secretsmanager_secret.redshift_routine_scheduler_secret_manager.id
  secret_string = <<EOF
   {
    "hostName": "${var.redshift_host_name}",
    "databaseName": "${var.redshift_database_name}",
    "userName": "${var.redshift_username}",
    "password": "${var.redshift_password}",
    "portNumber": "${var.redshift_port}"
   }
EOF
}

output "redshift_routine_scheduler_secret_manager_arn" {
  value = aws_secretsmanager_secret.redshift_routine_scheduler_secret_manager.arn
}
