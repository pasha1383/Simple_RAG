import sys
import os

# این خط میگه Python کد Lambda رو پیدا کنه
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambdas', 'normalizer'))

os.environ["AWS_ENDPOINT_URL"] = "http://localhost:4566"
os.environ["AWS_ACCESS_KEY_ID"] = "test"
os.environ["AWS_SECRET_ACCESS_KEY"] = "test"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

from handler import chunk_text, extract_text_from_pdf

# تست chunk_text
sample_text = "This is Simple Test Text " * 100
chunks = chunk_text(sample_text, chunk_size=20, overlap=5)

print(f"تعداد chunk ها: {len(chunks)}")
print(f"chunk 1: {chunks[0][:100]}")
print(f"chunk 2: {chunks[1][:100]}")
print("\n✅ Normalizer test passed!")