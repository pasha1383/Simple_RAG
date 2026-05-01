variable "project_name" {
  description = "نام پروژه - توی اسم همه resource ها استفاده میشه"
  type        = string
  default     = "rag-opensearch"
}

variable "environment" {
  description = "محیط اجرا: local, dev, prod"
  type        = string
  default     = "local"
}

variable "s3_bucket_name" {
  description = "نام bucket برای ذخیره اسناد"
  type        = string
  default     = "rag-documents"
}

