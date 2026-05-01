# این یه S3 bucket میسازه برای ذخیره اسناد PDF
resource "aws_s3_bucket" "documents" {
  bucket = var.s3_bucket_name

  tags = {
    Name        = var.s3_bucket_name
    Environment = var.environment
    Project     = var.project_name
  }
}

# versioning یعنی هر بار که فایل آپلود میشه
# نسخه قبلیش هم نگه داشته میشه
resource "aws_s3_bucket_versioning" "documents" {
  bucket = aws_s3_bucket.documents.id

  versioning_configuration {
    status = "Enabled"
  }
}