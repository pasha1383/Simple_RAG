# بعد از terraform apply، این مقادیر رو نشون میده
output "s3_bucket_name" {
  description = "نام S3 bucket ساخته شده"
  value       = aws_s3_bucket.documents.id
}

output "lambda_role_arn" {
  description = "آدرس نقش Lambda"
  value       = aws_iam_role.lambda_role.arn
}