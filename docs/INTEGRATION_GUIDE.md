# DataDoctor.AI Integration Guide

## Overview

This guide shows you how to integrate DataDoctor.AI into your CRM platform, application, or workflow.

## Table of Contents

- [Integration Patterns](#integration-patterns)
- [CRM Platform Integration](#crm-platform-integration)
- [Web Application Integration](#web-application-integration)
- [CLI Integration](#cli-integration)
- [Workflow Automation](#workflow-automation)
- [Best Practices](#best-practices)

## Integration Patterns

### Pattern 1: Direct API Integration

Use REST API directly for maximum flexibility:

```javascript
// Example: JavaScript/Node.js
const axios = require('axios');

const DATADOCTOR_API = 'http://localhost:8000';
const API_KEY = 'dd_your_api_key';

async function cleanCRMData(csvFile) {
  // Upload file
  const formData = new FormData();
  formData.append('file', csvFile);

  const uploadResponse = await axios.post(
    `${DATADOCTOR_API}/v1/upload`,
    formData,
    { headers: { 'X-API-Key': API_KEY } }
  );

  const fileId = uploadResponse.data.file_id;

  // Run deduplication
  const dedupeResponse = await axios.post(
    `${DATADOCTOR_API}/v1/deduplicate`,
    {
      file_id: fileId,
      dedupe_method: 'blocking',
      threshold: 85,
      async_processing: false
    },
    { headers: { 'X-API-Key': API_KEY } }
  );

  // Download cleaned file
  const cleanResponse = await axios.post(
    `${DATADOCTOR_API}/v1/apply`,
    {
      file_id: fileId,
      job_id: dedupeResponse.data.job_id,
      apply_all: true
    },
    {
      headers: { 'X-API-Key': API_KEY },
      responseType: 'blob'
    }
  );

  return cleanResponse.data;
}
```

### Pattern 2: Python SDK Integration

Use the Python SDK for quick integration:

```python
from datadoctor import DataDoctorClient

def clean_crm_data(input_file, output_file):
    client = DataDoctorClient(
        api_key="dd_your_api_key",
        base_url="http://localhost:8000"
    )

    return client.clean_file(
        input_path=input_file,
        output_path=output_file,
        threshold=85
    )
```

### Pattern 3: Webhook Integration

Use webhooks for async processing:

```python
from datadoctor import DataDoctorClient
from flask import Flask, request, jsonify

app = Flask(__name__)
client = DataDoctorClient(api_key="dd_your_api_key")

# Webhook endpoint
@app.route('/webhook/datadoctor', methods=['POST'])
def datadoctor_webhook():
    data = request.json
    job_id = data['job_id']
    status = data['status']

    if status == 'completed':
        # Process completed job
        result = data['result']
        print(f"Job {job_id} completed: {result['duplicates_found']} duplicates found")
        # Download cleaned file, update database, etc.
    elif status == 'failed':
        # Handle failure
        print(f"Job {job_id} failed: {data['error']}")

    return jsonify({'status': 'received'})

# Start async job
def process_file(file_path):
    file_id = client.upload_file(file_path)
    result = client.deduplicate(
        file_id=file_id,
        async_processing=True,
        webhook_url='https://myapp.com/webhook/datadoctor'
    )
    return result['job_id']
```

## CRM Platform Integration

### Salesforce Integration

```python
from simple_salesforce import Salesforce
from datadoctor import DataDoctorClient
import pandas as pd

# Connect to Salesforce
sf = Salesforce(
    username='your_username',
    password='your_password',
    security_token='your_token'
)

# Export contacts
query = "SELECT Id, FirstName, LastName, Email, Phone, Company FROM Contact"
contacts = sf.query_all(query)
df = pd.DataFrame(contacts['records'])

# Save to CSV
df.to_csv('salesforce_contacts.csv', index=False)

# Clean with DataDoctor
client = DataDoctorClient(api_key="dd_your_api_key")
file_id = client.upload_file('salesforce_contacts.csv')

result = client.deduplicate(file_id, threshold=85)
print(f"Found {result['result']['duplicates_found']} duplicate contacts")

# Download cleaned data
client.download_cleaned_file(file_id, 'salesforce_contacts_cleaned.csv')

# Update Salesforce (merge duplicates, etc.)
cleaned_df = pd.read_csv('salesforce_contacts_cleaned.csv')
# ... implement merge logic ...
```

### HubSpot Integration

```python
from hubspot import HubSpot
from datadoctor import DataDoctorClient
import pandas as pd

# Connect to HubSpot
hubspot = HubSpot(access_token='your_access_token')

# Export contacts
contacts = hubspot.crm.contacts.get_all()
df = pd.DataFrame([c.to_dict() for c in contacts])

# Clean with DataDoctor
client = DataDoctorClient(api_key="dd_your_api_key")
result = client.clean_file(
    input_path='hubspot_contacts.csv',
    output_path='hubspot_contacts_cleaned.csv'
)

# Merge duplicates in HubSpot
# ... implement merge logic using HubSpot API ...
```

### Pipedrive Integration

```python
from pipedrive.client import Client
from datadoctor import DataDoctorClient

# Connect to Pipedrive
pipedrive = Client(domain='https://api.pipedrive.com')
pipedrive.set_api_token('your_api_token')

# Export persons
persons = pipedrive.persons.get_all_persons()
# Convert to CSV and clean with DataDoctor
# ... similar to above examples ...
```

## Web Application Integration

### Flask Example

```python
from flask import Flask, request, send_file, jsonify
from datadoctor import DataDoctorClient
import os

app = Flask(__name__)
client = DataDoctorClient(api_key=os.getenv('DATADOCTOR_API_KEY'))

@app.route('/clean', methods=['POST'])
def clean_data():
    # Get uploaded file
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    # Save temporarily
    temp_input = f'/tmp/{file.filename}'
    temp_output = f'/tmp/cleaned_{file.filename}'
    file.save(temp_input)

    try:
        # Clean with DataDoctor
        result = client.clean_file(
            input_path=temp_input,
            output_path=temp_output,
            threshold=request.form.get('threshold', 85)
        )

        # Return cleaned file
        return send_file(
            temp_output,
            as_attachment=True,
            download_name=f'cleaned_{file.filename}'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        # Cleanup
        if os.path.exists(temp_input):
            os.remove(temp_input)
```

### Django Example

```python
# views.py
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from datadoctor import DataDoctorClient
import os

client = DataDoctorClient(api_key=os.getenv('DATADOCTOR_API_KEY'))

@csrf_exempt
def clean_data(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']

        # Save temporarily
        temp_input = f'/tmp/{uploaded_file.name}'
        temp_output = f'/tmp/cleaned_{uploaded_file.name}'

        with open(temp_input, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        try:
            # Clean with DataDoctor
            result = client.clean_file(
                input_path=temp_input,
                output_path=temp_output
            )

            # Return cleaned file
            response = FileResponse(
                open(temp_output, 'rb'),
                content_type='text/csv'
            )
            response['Content-Disposition'] = f'attachment; filename="cleaned_{uploaded_file.name}"'
            return response
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)
```

### FastAPI Example

```python
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse
from datadoctor import DataDoctorClient
import os

app = FastAPI()
client = DataDoctorClient(api_key=os.getenv('DATADOCTOR_API_KEY'))

@app.post("/clean")
async def clean_data(file: UploadFile = File(...), threshold: int = 85):
    # Save uploaded file
    temp_input = f"/tmp/{file.filename}"
    temp_output = f"/tmp/cleaned_{file.filename}"

    with open(temp_input, "wb") as buffer:
        buffer.write(await file.read())

    try:
        # Clean with DataDoctor
        result = client.clean_file(
            input_path=temp_input,
            output_path=temp_output,
            threshold=threshold
        )

        # Return cleaned file
        return FileResponse(
            temp_output,
            media_type="text/csv",
            filename=f"cleaned_{file.filename}"
        )
    finally:
        # Cleanup
        if os.path.exists(temp_input):
            os.remove(temp_input)
```

## CLI Integration

### Bash Script

```bash
#!/bin/bash

API_KEY="dd_your_api_key"
API_URL="http://localhost:8000"
INPUT_FILE="$1"
OUTPUT_FILE="$2"

# Upload file
echo "Uploading $INPUT_FILE..."
UPLOAD_RESPONSE=$(curl -s -X POST \
  -H "X-API-Key: $API_KEY" \
  -F "file=@$INPUT_FILE" \
  "$API_URL/v1/upload")

FILE_ID=$(echo $UPLOAD_RESPONSE | jq -r '.file_id')
echo "File ID: $FILE_ID"

# Run deduplication
echo "Running deduplication..."
DEDUPE_RESPONSE=$(curl -s -X POST \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"file_id\": \"$FILE_ID\", \"threshold\": 85, \"dedupe_method\": \"blocking\"}" \
  "$API_URL/v1/deduplicate")

JOB_ID=$(echo $DEDUPE_RESPONSE | jq -r '.job_id')
DUPLICATES=$(echo $DEDUPE_RESPONSE | jq -r '.result.duplicates_found')
echo "Found $DUPLICATES duplicates (Job ID: $JOB_ID)"

# Download cleaned file
echo "Downloading cleaned file to $OUTPUT_FILE..."
curl -s -X POST \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"file_id\": \"$FILE_ID\", \"job_id\": \"$JOB_ID\", \"apply_all\": true}" \
  "$API_URL/v1/apply" \
  -o "$OUTPUT_FILE"

echo "Done! Cleaned file saved to $OUTPUT_FILE"
```

### Python CLI Tool

Create `datadoctor/cli.py`:

```python
"""CLI tool for DataDoctor.AI"""
import click
from datadoctor import DataDoctorClient
import os

@click.group()
def cli():
    """DataDoctor.AI CLI"""
    pass

@cli.command()
@click.argument('input_file')
@click.argument('output_file')
@click.option('--api-key', envvar='DATADOCTOR_API_KEY', required=True)
@click.option('--threshold', default=85, type=int)
@click.option('--method', default='blocking', type=click.Choice(['pairwise', 'blocking', 'embedding']))
def clean(input_file, output_file, api_key, threshold, method):
    """Clean and deduplicate a CSV file"""
    client = DataDoctorClient(api_key=api_key)

    click.echo(f"Cleaning {input_file}...")
    result = client.clean_file(
        input_path=input_file,
        output_path=output_file,
        dedupe_method=method,
        threshold=threshold
    )

    duplicates = result.get('result', {}).get('duplicates_found', 0)
    click.echo(f"✓ Found and merged {duplicates} duplicates")
    click.echo(f"✓ Saved to {output_file}")

def main():
    cli()

if __name__ == '__main__':
    main()
```

Usage:
```bash
# Set API key
export DATADOCTOR_API_KEY="dd_your_api_key"

# Clean a file
datadoctor clean messy_data.csv cleaned_data.csv --threshold 85
```

## Workflow Automation

### Scheduled Cleaning (Cron)

```bash
# crontab -e
# Clean CRM data every night at 2 AM
0 2 * * * /path/to/clean_crm.sh >> /var/log/datadoctor.log 2>&1
```

### Airflow DAG

```python
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
from datadoctor import DataDoctorClient

def clean_crm_data():
    client = DataDoctorClient(api_key="dd_your_api_key")
    client.clean_file(
        input_path='/data/crm_export.csv',
        output_path='/data/crm_cleaned.csv'
    )

with DAG(
    'crm_data_cleaning',
    start_date=datetime(2025, 1, 1),
    schedule_interval='@daily',
    catchup=False
) as dag:

    clean_task = PythonOperator(
        task_id='clean_crm_data',
        python_callable=clean_crm_data
    )
```

### GitHub Actions

```yaml
# .github/workflows/clean-data.yml
name: Clean CRM Data

on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM
  workflow_dispatch:  # Manual trigger

jobs:
  clean:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          pip install datadoctor-ai

      - name: Clean CRM data
        env:
          DATADOCTOR_API_KEY: ${{ secrets.DATADOCTOR_API_KEY }}
        run: |
          python scripts/clean_crm.py
```

## Best Practices

### 1. Error Handling

Always implement proper error handling:

```python
from datadoctor import DataDoctorClient, APIError, DataDoctorException

client = DataDoctorClient(api_key="dd_your_api_key")

try:
    result = client.clean_file("data.csv", "cleaned.csv")
except APIError as e:
    if e.status_code == 429:
        # Rate limit hit - retry later
        print("Rate limit exceeded, retrying in 60 seconds...")
        time.sleep(60)
        result = client.clean_file("data.csv", "cleaned.csv")
    elif e.status_code == 401:
        # Invalid API key
        print("Invalid API key")
    else:
        print(f"API error: {e}")
except DataDoctorException as e:
    print(f"DataDoctor error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### 2. Use Async Processing for Large Files

```python
# For files > 10MB, use async processing
file_size = os.path.getsize("large_file.csv")

if file_size > 10 * 1024 * 1024:  # 10MB
    file_id = client.upload_file("large_file.csv")
    result = client.deduplicate(
        file_id=file_id,
        async_processing=True,
        webhook_url="https://myapp.com/webhook"
    )
    job_id = result["job_id"]
    # Process webhook or poll for status
else:
    # Synchronous for small files
    result = client.clean_file("large_file.csv", "cleaned.csv")
```

### 3. Rate Limit Awareness

```python
# Check rate limits before bulk operations
status = client.get_rate_limit_status()

if status['minute_remaining'] < 10:
    print("Low on rate limit, waiting...")
    time.sleep(60)

# Proceed with operation
result = client.deduplicate(file_id)
```

### 4. Secure API Key Storage

```python
# Use environment variables
import os
API_KEY = os.getenv('DATADOCTOR_API_KEY')

# Or use a secrets manager
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
client_kv = SecretClient(vault_url="https://myvault.vault.azure.net", credential=credential)
API_KEY = client_kv.get_secret("datadoctor-api-key").value
```

### 5. Monitor and Log

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

client = DataDoctorClient(api_key=API_KEY)

logger.info("Starting data cleaning...")
result = client.clean_file("data.csv", "cleaned.csv")
logger.info(f"Cleaned data: {result['result']['duplicates_found']} duplicates found")
```

## Support

For integration help:
- Documentation: https://docs.datadoctor.ai
- GitHub Issues: https://github.com/yourusername/DoctorAI/issues
- Email: support@datadoctor.ai
