import json
import boto3
import os
from pypdf import PdfReader
from io import BytesIO

# اتصال به S3 - اگه LocalStack باشه از endpoint_url استفاده میکنه
def get_s3_client():
    endpoint_url = os.environ.get("AWS_ENDPOINT_URL", None)
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"),
        region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
    )


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """متن رو از PDF استخراج میکنه"""
    reader = PdfReader(BytesIO(pdf_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    متن رو به تکه‌های کوچیک تقسیم میکنه
    
    chunk_size: هر تکه چند کلمه باشه
    overlap: چند کلمه بین تکه‌ها مشترک باشه
             (برای اینکه context از دست نره)
    """
    words = text.split()
    chunks = []
    
    i = 0
    while i < len(words):
        # یه تکه از i تا i+chunk_size
        chunk = words[i : i + chunk_size]
        chunks.append(" ".join(chunk))
        # برای chunk بعدی، overlap کلمه عقب بر میگردیم
        i += chunk_size - overlap
    
    return chunks


def handler(event, context):
    """
    این تابع وقتی یه فایل به S3 آپلود میشه اجرا میشه
    
    event: اطلاعات فایل آپلود شده
    context: اطلاعات Lambda (لازم نداریم)
    """
    s3 = get_s3_client()
    
    # اطلاعات فایل آپلود شده رو از event میگیریم
    bucket_name = event["bucket"]
    file_key = event["key"]
    
    print(f"Processing file: {file_key} from bucket: {bucket_name}")
    
    # فایل رو از S3 دانلود میکنیم
    response = s3.get_object(Bucket=bucket_name, Key=file_key)
    file_bytes = response["Body"].read()
    
    # متن رو استخراج میکنیم
    if file_key.endswith(".pdf"):
        text = extract_text_from_pdf(file_bytes)
    else:
        # برای فایل‌های متنی
        text = file_bytes.decode("utf-8")
    
    print(f"Extracted {len(text)} characters")
    
    # به تکه‌های کوچیک تقسیم میکنیم
    chunks = chunk_text(text, chunk_size=500, overlap=50)
    
    print(f"Created {len(chunks)} chunks")
    
    # هر chunk رو با metadata ذخیره میکنیم
    result = []
    for i, chunk in enumerate(chunks):
        result.append({
            "chunk_id": f"{file_key}_chunk_{i}",
            "source_file": file_key,
            "chunk_index": i,
            "total_chunks": len(chunks),
            "text": chunk,
        })
    
    return {
        "statusCode": 200,
        "chunks": result,
        "total_chunks": len(chunks),
        "source_file": file_key,
    }