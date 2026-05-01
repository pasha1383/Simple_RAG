import sys
import os

# path های درست
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, 'lambdas', 'normalizer'))
sys.path.insert(0, os.path.join(BASE_DIR, 'lambdas', 'embedder'))

os.environ["AWS_ENDPOINT_URL"] = "http://localhost:4566"
os.environ["AWS_ACCESS_KEY_ID"] = "test"
os.environ["AWS_SECRET_ACCESS_KEY"] = "test"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["OPENSEARCH_HOST"] = "localhost"
os.environ["OPENSEARCH_PORT"] = "9063"
os.environ["OPENSEARCH_INDEX"] = "rag-documents"

import importlib.util

# لود normalizer
spec = importlib.util.spec_from_file_location(
    "normalizer",
    os.path.join(BASE_DIR, 'lambdas', 'normalizer', 'handler.py')
)
normalizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalizer)

# لود embedder
spec2 = importlib.util.spec_from_file_location(
    "embedder",
    os.path.join(BASE_DIR, 'lambdas', 'embedder', 'handler.py')
)
embedder = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(embedder)

# متن نمونه
sample_text = """
RAG یا Retrieval Augmented Generation یک روش هوش مصنوعی است.
این روش اطلاعات مرتبط رو از یه پایگاه داده پیدا میکنه.
بعد این اطلاعات رو به مدل زبانی میده تا جواب بهتری بده.
OpenSearch یه موتور جستجوی قدرتمنده که از vector search پشتیبانی میکنه.
Terraform یه ابزار Infrastructure as Code هست.
"""

# chunk بساز
chunks_text = normalizer.chunk_text(sample_text, chunk_size=20, overlap=3)

formatted_chunks = []
for i, chunk in enumerate(chunks_text):
    formatted_chunks.append({
        "chunk_id": f"test_doc_chunk_{i}",
        "source_file": "test_doc.txt",
        "chunk_index": i,
        "total_chunks": len(chunks_text),
        "text": chunk,
    })

print(f"تعداد chunks: {len(formatted_chunks)}")
print("در حال ساخت embeddings و ذخیره در OpenSearch...")

result = embedder.handler({"chunks": formatted_chunks}, None)

print(f"\n✅ نتیجه: {result}")
print(f"تعداد chunk های ذخیره شده: {result['indexed_count']}")