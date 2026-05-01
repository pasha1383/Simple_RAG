# RAG System with AWS + OpenSearch

A production-ready RAG (Retrieval Augmented Generation) pipeline built with:
- **AWS S3** — Document storage
- **AWS Lambda** — Serverless processing
- **OpenSearch** — Vector search
- **Terraform** — Infrastructure as Code

## Architecture
1. Upload documents to S3
2. Lambda normalizes and chunks documents
3. Lambda generates embeddings
4. Store vectors in OpenSearch
5. Query pipeline retrieves relevant context
6. LLM generates answers

## Local Development
Uses LocalStack to simulate AWS services locally.

## Setup
```bash
terraform init
terraform apply
```