# DataDoctor.AI API Documentation

## Overview

DataDoctor.AI is a production-ready API for AI-powered CRM data cleaning and deduplication. It helps you:

- Detect duplicate records using fuzzy matching, blocking, or AI embeddings
- Score data quality with health metrics
- Merge duplicate records intelligently
- Clean and standardize CRM data

## Table of Contents

- [Getting Started](#getting-started)
- [Authentication](#authentication)
- [Rate Limiting](#rate-limiting)
- [API Endpoints](#api-endpoints)
- [Python SDK](#python-sdk)
- [Error Handling](#error-handling)
- [Webhooks](#webhooks)

## Getting Started

### Base URL

```
http://localhost:8000  # Local development
https://api.datadoctor.ai  # Production (example)
```

### Authentication

All API requests require authentication using an API key passed in the `X-API-Key` header:

```bash
curl -H "X-API-Key: dd_your_api_key_here" \
  http://localhost:8000/health
```

### Quick Start Example

```python
from datadoctor import DataDoctorClient

# Initialize client
client = DataDoctorClient(
    api_key="dd_your_api_key",
    base_url="http://localhost:8000"
)

# Clean a file
client.clean_file(
    input_path="messy_data.csv",
    output_path="cleaned_data.csv",
    threshold=85
)
```

## Authentication

### Getting an API Key

Use the master API key to create new API keys:

```bash
curl -X POST http://localhost:8000/v1/admin/api-keys \
  -H "X-API-Key: your_master_key" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "name": "My Application"
  }'
```

Response:
```json
{
  "api_key": "dd_abc123...",
  "user_id": "user123",
  "name": "My Application",
  "created_at": "2025-10-11T12:00:00",
  "message": "Store this key securely - it won't be shown again"
}
```

### Setting Master API Key

Set the master key via environment variable:

```bash
export MASTER_API_KEY="dd_your_secure_master_key"
```

Or in `.env` file:
```
MASTER_API_KEY=dd_your_secure_master_key
```

## Rate Limiting

Default rate limits:
- **60 requests per minute**
- **1000 requests per hour**

### Check Your Rate Limit

```bash
curl -H "X-API-Key: dd_your_api_key" \
  http://localhost:8000/v1/rate-limit
```

Response:
```json
{
  "requests_this_minute": 5,
  "requests_this_hour": 42,
  "limit_per_minute": 60,
  "limit_per_hour": 1000,
  "minute_remaining": 55,
  "hour_remaining": 958
}
```

### Rate Limit Headers

Rate limit exceeded responses include retry information:

```
HTTP/1.1 429 Too Many Requests
Retry-After: 60
```

## API Endpoints

### Health Check

Check API status:

```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-10-11T12:00:00",
  "version": "1.0.0"
}
```

### Upload File

Upload a CSV file for processing:

```bash
POST /v1/upload
```

**Request:**
```bash
curl -X POST http://localhost:8000/v1/upload \
  -H "X-API-Key: dd_your_api_key" \
  -F "file=@messy_data.csv"
```

**Response:**
```json
{
  "filename": "messy_data.csv",
  "file_id": "a1b2c3d4e5f6g7h8",
  "size_bytes": 524288,
  "uploaded_at": "2025-10-11T12:00:00"
}
```

### Analyze Data Quality

Analyze data quality without deduplication:

```bash
POST /v1/analyze
```

**Request:**
```json
{
  "file_id": "a1b2c3d4e5f6g7h8",
  "important_fields": ["name", "email", "phone", "company"]
}
```

**Response:**
```json
{
  "file_id": "a1b2c3d4e5f6g7h8",
  "total_records": 1000,
  "columns": ["name", "email", "phone", "company", "address"],
  "data_quality_summary": {
    "average_score": 72.5,
    "clean": 450,
    "needs_fix": 350,
    "poor": 200
  },
  "quality_metrics": {
    "avg_completeness": 85.2,
    "avg_uniqueness": 68.4,
    "avg_consistency": 63.9
  }
}
```

### Run Deduplication

Detect duplicate records:

```bash
POST /v1/deduplicate
```

**Request:**
```json
{
  "file_id": "a1b2c3d4e5f6g7h8",
  "dedupe_method": "blocking",
  "threshold": 85,
  "fields_for_dedupe": ["name", "email"],
  "async_processing": false,
  "webhook_url": null
}
```

**Parameters:**
- `file_id` (required): File ID from upload
- `dedupe_method` (optional): `pairwise`, `blocking`, or `embedding` (default: `blocking`)
- `threshold` (optional): Similarity threshold 0-100 (default: 85)
- `fields_for_dedupe` (optional): Specific fields to match on
- `async_processing` (optional): Run asynchronously (default: false)
- `webhook_url` (optional): Webhook URL for async completion

**Response:**
```json
{
  "job_id": "job_abc123",
  "status": "completed",
  "result": {
    "duplicates_found": 47,
    "merge_plan_count": 47,
    "total_records": 1000,
    "data_quality": {
      "clean": 450,
      "needs_fix": 350,
      "poor": 200
    },
    "merge_plan_path": "a1b2c3d4e5f6g7h8.job_abc123.merge_plan.json"
  },
  "async": false
}
```

### Apply Deduplication

Apply merges and download cleaned file:

```bash
POST /v1/apply
```

**Request:**
```json
{
  "file_id": "a1b2c3d4e5f6g7h8",
  "job_id": "job_abc123",
  "approved_pairs": null,
  "apply_all": true,
  "output_format": "csv"
}
```

**Parameters:**
- `file_id` (required): File ID from upload
- `job_id` (optional): Job ID from deduplication
- `approved_pairs` (optional): Specific pairs to merge `[[i, j], [k, l]]`
- `apply_all` (optional): Apply all merges (default: false)
- `output_format` (optional): `csv` or `json` (default: csv)

**Response:**
Returns the cleaned file as a download.

### Get Job Status

Check status of async job:

```bash
GET /v1/jobs/{job_id}
```

**Response:**
```json
{
  "job_id": "job_abc123",
  "status": "completed",
  "created_at": "2025-10-11T12:00:00",
  "updated_at": "2025-10-11T12:01:30",
  "result": {
    "duplicates_found": 47,
    "merge_plan_count": 47
  },
  "error": null
}
```

**Job Statuses:**
- `pending`: Job queued
- `processing`: Currently running
- `completed`: Successfully finished
- `failed`: Error occurred

## Python SDK

### Installation

```bash
pip install datadoctor-ai
```

### Usage Examples

#### Basic Usage

```python
from datadoctor import DataDoctorClient

client = DataDoctorClient(
    api_key="dd_your_api_key",
    base_url="http://localhost:8000"
)

# One-line file cleaning
result = client.clean_file(
    input_path="messy_data.csv",
    output_path="cleaned_data.csv",
    threshold=85
)
```

#### Advanced Usage

```python
from datadoctor import DataDoctorClient

client = DataDoctorClient(api_key="dd_your_api_key")

# 1. Upload file
file_id = client.upload_file("messy_data.csv")

# 2. Analyze quality
quality = client.analyze_data_quality(file_id)
print(f"Average score: {quality['data_quality_summary']['average_score']}")

# 3. Run deduplication
result = client.deduplicate(
    file_id=file_id,
    dedupe_method="blocking",
    threshold=85
)

print(f"Found {result['result']['duplicates_found']} duplicates")

# 4. Download cleaned file
client.download_cleaned_file(
    file_id=file_id,
    output_path="cleaned_data.csv",
    job_id=result["job_id"],
    apply_all=True
)
```

#### Async Processing

```python
# Start async job
result = client.deduplicate(
    file_id=file_id,
    async_processing=True,
    webhook_url="https://myapp.com/webhook"
)

job_id = result["job_id"]

# Wait for completion
completed = client.wait_for_job(job_id, max_wait=300)
print(completed["result"])
```

#### Context Manager

```python
with DataDoctorClient(api_key="dd_your_api_key") as client:
    file_id = client.upload_file("data.csv")
    result = client.deduplicate(file_id)
    client.download_cleaned_file(file_id, "cleaned.csv")
```

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message here"
}
```

### Common HTTP Status Codes

- `200 OK`: Success
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Missing or invalid API key
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

### Python SDK Error Handling

```python
from datadoctor import DataDoctorClient, APIError

client = DataDoctorClient(api_key="dd_your_api_key")

try:
    result = client.deduplicate("invalid_file_id")
except APIError as e:
    print(f"API Error {e.status_code}: {e.message}")
    print(f"Details: {e.detail}")
```

## Webhooks

### Configuring Webhooks

Pass a webhook URL when starting async processing:

```python
result = client.deduplicate(
    file_id=file_id,
    async_processing=True,
    webhook_url="https://myapp.com/webhook/datadoctor"
)
```

### Webhook Payload

When a job completes, DataDoctor will POST to your webhook URL:

**Success:**
```json
{
  "job_id": "job_abc123",
  "status": "completed",
  "result": {
    "duplicates_found": 47,
    "merge_plan_count": 47,
    "total_records": 1000
  }
}
```

**Failure:**
```json
{
  "job_id": "job_abc123",
  "status": "failed",
  "error": "Error message here"
}
```

### Webhook Security

Enable webhook secrets in your configuration:

```bash
export WEBHOOK_SECRET="your_secret_key"
```

Verify webhook signatures in your handler (implementation varies by framework).

## Configuration

### Environment Variables

```bash
# API Settings
API_TITLE="DataDoctor.AI API"
API_VERSION="1.0.0"
HOST="0.0.0.0"
PORT=8000
DEBUG=false

# Authentication
REQUIRE_API_KEY=true
MASTER_API_KEY="dd_your_master_key"

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# File Upload
MAX_UPLOAD_SIZE_MB=50
UPLOAD_DIR="uploads"

# OpenAI (optional)
OPENAI_API_KEY="sk-..."

# CORS
CORS_ENABLED=true
CORS_ORIGINS="*"

# Webhooks
WEBHOOK_ENABLED=true
WEBHOOK_SECRET="your_secret"
```

## Support

For issues and questions:
- GitHub: https://github.com/yourusername/DoctorAI/issues
- Email: support@datadoctor.ai
- Documentation: https://docs.datadoctor.ai
