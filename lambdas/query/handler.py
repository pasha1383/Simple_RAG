import os
from sentence_transformers import SentenceTransformer
from opensearchpy import OpenSearch

MODEL_NAME = "all-MiniLM-L6-v2"
model = None

def get_model():
    global model
    if model is None:
        print("Loading model...")
        model = SentenceTransformer(MODEL_NAME)
        print("Model loaded!")
    return model


def get_opensearch_client():
    host = os.environ.get("OPENSEARCH_HOST", "localhost")
    port = int(os.environ.get("OPENSEARCH_PORT", "9200"))
    return OpenSearch(
        hosts=[{"host": host, "port": port}],
        http_compress=True,
        use_ssl=False,
        verify_certs=False,
    )


def search_similar_chunks(query: str, index_name: str, top_k: int = 3) -> list:
    """
    سوال رو به embedding تبدیل میکنه
    و شبیه‌ترین chunk ها رو از OpenSearch پیدا میکنه
    """
    embedding_model = get_model()
    os_client = get_opensearch_client()

    # سوال رو به vector تبدیل کن
    query_embedding = embedding_model.encode(query).tolist()

    # توی OpenSearch جستجو کن
    # knn یعنی k-nearest neighbors - شبیه‌ترین vectorها رو پیدا کن
    search_body = {
        "size": top_k,
        "query": {
            "knn": {
                "embedding": {
                    "vector": query_embedding,
                    "k": top_k,
                }
            }
        },
        # فقط این فیلدها رو برگردون
        "_source": ["text", "source_file", "chunk_id"],
    }

    response = os_client.search(index=index_name, body=search_body)
    
    # نتایج رو استخراج کن
    hits = response["hits"]["hits"]
    results = []
    for hit in hits:
        results.append({
            "text": hit["_source"]["text"],
            "source_file": hit["_source"]["source_file"],
            "chunk_id": hit["_source"]["chunk_id"],
            "score": hit["_score"],  # امتیاز شباهت
        })
    
    return results


def build_prompt(query: str, context_chunks: list) -> str:
    """
    prompt رو برای LLM میسازه
    context + سوال رو با هم ترکیب میکنه
    """
    context = "\n\n".join([
        f"[منبع {i+1}]: {chunk['text']}"
        for i, chunk in enumerate(context_chunks)
    ])

    prompt = f"""با استفاده از اطلاعات زیر به سوال جواب بده.
فقط از اطلاعات داده شده استفاده کن.
اگه جواب توی اطلاعات نبود، بگو "اطلاعات کافی ندارم".

اطلاعات:
{context}

سوال: {query}

جواب:"""

    return prompt


def handler(event, context):
    """
    query pipeline اصلی
    سوال میگیره و جواب میده
    """
    query = event.get("query", "")
    index_name = os.environ.get("OPENSEARCH_INDEX", "rag-documents")
    top_k = event.get("top_k", 3)

    if not query:
        return {"statusCode": 400, "message": "No query provided"}

    print(f"Query: {query}")

    # شبیه‌ترین chunk ها رو پیدا کن
    similar_chunks = search_similar_chunks(query, index_name, top_k)
    print(f"Found {len(similar_chunks)} relevant chunks")

    # prompt بساز
    prompt = build_prompt(query, similar_chunks)

    return {
        "statusCode": 200,
        "query": query,
        "relevant_chunks": similar_chunks,
        "prompt": prompt,
        "message": "در فاز بعدی این prompt رو به LLM میدیم",
    }