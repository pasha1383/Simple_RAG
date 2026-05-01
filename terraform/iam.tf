# یه "نقش" برای Lambda میسازیم
# مثل اینکه به یه کارمند کارت شناسایی میدیم
resource "aws_iam_role" "lambda_role" {
  name = "${var.project_name}-lambda-role"

  # این میگه: Lambda مجازه از این نقش استفاده کنه
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

# این policy میگه Lambda چیکار میتونه بکنه
# مثل لیست دسترسی‌های اون کارمند
resource "aws_iam_role_policy" "lambda_policy" {
  name = "${var.project_name}-lambda-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",    # خوندن فایل
          "s3:PutObject",    # نوشتن فایل
          "s3:ListBucket"    # لیست فایل‌ها
        ]
        Resource = [
          "arn:aws:s3:::${var.s3_bucket_name}",
          "arn:aws:s3:::${var.s3_bucket_name}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "*"
      }
    ]
  })
}