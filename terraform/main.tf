provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    kinesis  = "http://localhost:4566"
    dynamodb = "http://localhost:4566"
    lambda   = "http://localhost:4566"
    iam      = "http://localhost:4566"
    sns      = "http://localhost:4566"
    cloudwatch = "http://localhost:4566"
  }
}

resource "aws_kinesis_stream" "orchard_stream" {
  name             = "orchard-data-stream"
  shard_count      = 1
  retention_period = 24
}

resource "aws_dynamodb_table" "drifts_table" {
  name           = "orchard-drifts"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "CorrelationID"
  range_key      = "Timestamp"

  attribute {
    name = "CorrelationID"
    type = "S"
  }

  attribute {
    name = "Timestamp"
    type = "S"
  }
}

resource "aws_sns_topic" "drift_alerts" {
  name = "orchard-drift-alerts"
}

resource "aws_iam_role" "lambda_role" {
  name = "orchard-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      },
    ]
  })
}

resource "aws_lambda_function" "comparator" {
  filename      = "lambda_function_payload.zip"
  function_name = "orchard-comparator"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.10"

  environment {
    variables = {
      DRIFTS_TABLE = aws_dynamodb_table.drifts_table.name
      SNS_TOPIC_ARN = aws_sns_topic.drift_alerts.arn
    }
  }
}

resource "aws_lambda_event_source_mapping" "kinesis_mapping" {
  event_source_arn  = aws_kinesis_stream.orchard_stream.arn
  function_name     = aws_lambda_function.comparator.arn
  starting_position = "LATEST"
}
