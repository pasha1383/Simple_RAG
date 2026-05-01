import json
import boto3
import os
from sentence_transformers import SentenceTransformer
from opensearchpy import OpenSearch

# مدل embedding - یه بار لود میشه و کش میشه
# این مدل رایگانه و روی سیستم خودت اجرا میشه
MODEL_NAME = "all-MiniLM-L6-v2"
model = None


def get_model():
    """مدل رو لود میکنه - فقط یه بار"""
    global model
    if model is None:
        print(f"Loading model: {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)
        print("Model loaded!")
    return model


def get_opensearch_client():
    """اتصال به OpenSearch"""
    host = os.environ.get("OPENSEARCH_HOST", "localhost")
    port = int(os.environ.get("OPENSEARCH_PORT", "9200"))

    return OpenSearch(
        hosts=[{"host": host, "port": port}],
        http_compress=True,
        use_ssl=False,
        verify_certs=False,
    )


def create_index_if_not_exists(client, index_name: str):
    """
    Index رو میسازه اگه وجود نداشته باشه
    Index توی OpenSearch مثل یه جدول توی دیتابیسه
    """
    if client.indices.exists(index=index_name):
        print(f"Index {index_name} already exists")
        return

    # تعریف ساختار index
    # مهم‌ترین قسمت: embedding با knn_vector
    index_body = {
        "settings": {
            "index": {
                "knn": True,  # جستجوی vector رو فعال میکنه
                "knn.algo_param.ef_search": 100,
            }
        },
        "mappings": {
            "properties": {
                "chunk_id": {"type": "keyword"},
                "source_file": {"type": "keyword"},
                "chunk_index": {"type": "integer"},
                "text": {"type": "text"},
                # اینجا vector رو ذخیره میکنیم
                "embedding": {
                    "type": "knn_vector",
                    "dimension": 384,  # all-MiniLM-L6-v2 همیشه 384 عدد میده
                }
            }
        }
    }

    client.indices.create(index=index_name, body=index_body)
    print(f"Index {index_name} created!")


def handler(event, context):
    """
    chunks رو میگیره، embedding میسازه و توی OpenSearch ذخیره میکنه

    event باید شامل chunks باشه که از Normalizer اومده
    """
    chunks = event.get("chunks", [])
    index_name = os.environ.get("OPENSEARCH_INDEX", "rag-documents")

    if not chunks:
        return {"statusCode": 400, "message": "No chunks provided"}

    print(f"Processing {len(chunks)} chunks")

    # مدل و OpenSearch رو آماده میکنیم
    embedding_model = get_model()
    os_client = get_opensearch_client()

    # index رو میسازیم اگه نباشه
    create_index_if_not_exists(os_client, index_name)

    # برای هر chunk:
    # 1. متنش رو به embedding تبدیل میکنیم
    # 2. توی OpenSearch ذخیره میکنیم
    indexed_count = 0

    for chunk in chunks:
        text = chunk["text"]

        # embedding بساز - لیستی از 384 عدد
        embedding = embedding_model.encode(text).tolist()

        # document رو توی OpenSearch ذخیره کن
        doc = {
            "chunk_id": chunk["chunk_id"],
            "source_file": chunk["source_file"],
            "chunk_index": chunk["chunk_index"],
            "text": text,
            "embedding": embedding,
        }

        os_client.index(
            index=index_name,
            id=chunk["chunk_id"],
            body=doc,
        )

        indexed_count += 1
        if indexed_count % 10 == 0:
            print(f"Indexed {indexed_count}/{len(chunks)} chunks")

    print(f"Done! Indexed {indexed_count} chunks")

    return {
        "statusCode": 200,
        "indexed_count": indexed_count,
        "index_name": index_name,
    }