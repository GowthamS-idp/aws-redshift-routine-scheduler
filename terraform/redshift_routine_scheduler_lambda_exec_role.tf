# IAM role and policies for the Redshift Routine Scheduler Lambda

resource "aws_iam_role" "idp_connect_analytics_redshift_routine_scheduler_lambda_role" {
  name               = "${var.env}_idp_connect_analytics_redshift_routine_scheduler_role"
  assume_role_policy = <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "lambda.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}
EOF

  tags = {
    BusinessSystemOwner = var.BusinessSystemOwner
    ProjectName         = var.ProjectName
    ApplicationService  = var.ApplicationService
    Classification      = var.Classification
    Environment         = var.env
    BusinessUnit        = var.BusinessUnit
    Repository          = var.Repository
    Name                = "${var.env}_dataservices_${var.region}_idp_connect_analytics_redshift_routine_scheduler_role"
  }
}

resource "aws_iam_policy" "idp_connect_analytics_redshift_routine_scheduler_policy" {
  name        = "${var.env}_idp_connect_analytics_redshift_routine_scheduler_policy"
  description = "Redshift routine scheduler lambda execution policy"
  policy      = <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
      {
            "Sid": "CloudWatchMetrics",
            "Effect": "Allow",
            "Action": "cloudwatch:PutMetricData",
            "Resource": "*"
        },
        {
            "Sid": "CloudWatchLogGroup",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogStream",
                "logs:DescribeLogStreams",
                "logs:CreateLogGroup"
            ],
            "Resource": "arn:aws:logs:${var.region}:${var.account_id}:log-group:*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "s3:*",
                "s3-object-lambda:*"
            ],
            "Resource": "*"
        },
        {
            "Sid": "CloudWatchLogStream",
            "Effect": "Allow",
            "Action": "logs:PutLogEvents",
            "Resource": "arn:aws:logs:${var.region}:${var.account_id}:log-group:*:log-stream:*"
        },
        {
            "Sid": "EC2NetworkInterface",
            "Effect": "Allow",
            "Action": [
                "ec2:CreateNetworkInterface",
                "ec2:AttachNetworkInterface"
            ],
            "Resource": [
                "arn:aws:ec2:${var.region}:${var.account_id}:subnet/*",
                "arn:aws:ec2:${var.region}:${var.account_id}:instance/*",
                "arn:aws:ec2:${var.region}:${var.account_id}:security-group/*",
                "arn:aws:ec2:${var.region}:${var.account_id}:network-interface/*"
            ]
        },
        {
            "Sid": "EC2Describe",
            "Effect": "Allow",
            "Action": [
                "ec2:DescribeInstances",
                "ec2:DescribeNetworkInterfaces",
                "ec2:DescribeVpcs",
                "ec2:DeleteNetworkInterface"
            ],
            "Resource": "*"
        },
        {
          "Effect": "Allow",
          "Action": ["secretsmanager:GetSecretValue"],
          "Resource": ["${aws_secretsmanager_secret.redshift_routine_scheduler_secret_manager.arn}"]
        },
        {
          "Effect": "Allow",
          "Action": [
            "kms:Encrypt",
            "kms:Decrypt",
            "kms:ReEncrypt*",
            "kms:GenerateDataKey*",
            "kms:DescribeKey"
          ],
          "Resource": [
            "arn:aws:kms:${var.region}:${var.account_id}:key/${var.kms_id}"
          ]
        }
  ]
}
EOF
}

resource "aws_iam_role_policy_attachment" "idp-connect-analytics-redshift-routine-scheduler-lambda-policy-attach" {
  role       = aws_iam_role.idp_connect_analytics_redshift_routine_scheduler_lambda_role.name
  policy_arn = aws_iam_policy.idp_connect_analytics_redshift_routine_scheduler_policy.arn
}
