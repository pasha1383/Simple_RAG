import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambdas', 'query'))

os.environ["OPENSEARCH_HOST"] = "localhost"
os.environ["OPENSEARCH_PORT"] = "9063"
os.environ["OPENSEARCH_INDEX"] = "rag-documents"

import handler as query_handler

# سوال بپرس
result = query_handler.handler({
    "query": "RAG چیست و چطور کار میکنه؟",
    "top_k": 3
}, None)

print("\n" + "="*50)
print(f"سوال: {result['query']}")
print("="*50)
print(f"\nتعداد chunk های مرتبط: {len(result['relevant_chunks'])}")
print("\nChunk های پیدا شده:")
for i, chunk in enumerate(result['relevant_chunks']):
    print(f"\n[{i+1}] score: {chunk['score']:.4f}")
    print(f"    متن: {chunk['text'][:100]}...")

print("\n" + "="*50)
print("Prompt ساخته شده برای LLM:")
print("="*50)
print(result['prompt'])
print("\n✅ Query Pipeline کار میکنه!")