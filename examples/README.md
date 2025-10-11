# DataDoctor.AI Examples

This directory contains usage examples for DataDoctor.AI API and SDK.

## Examples

### 1. Basic Usage (`basic_usage.py`)
Simple example showing how to clean a CSV file using the Python SDK.

```bash
python basic_usage.py
```

### 2. Async Processing (`async_processing.py`)
Example of async job processing for large files.

```bash
python async_processing.py
```

### 3. CRM Integration (`crm_integration.py`)
Example showing how to integrate with Salesforce or other CRMs.

```bash
python crm_integration.py
```

## Setup

1. Install DataDoctor SDK:
```bash
pip install datadoctor-ai
```

2. Set your API key:
```bash
export DATADOCTOR_API_KEY="dd_your_api_key"
```

3. Start the DataDoctor API server:
```bash
datadoctor-server
```

4. Run examples:
```bash
python examples/basic_usage.py
```

## More Examples

See the [Integration Guide](../docs/INTEGRATION_GUIDE.md) for more advanced examples including:
- Web application integration (Flask, Django, FastAPI)
- Workflow automation (Airflow, GitHub Actions)
- CLI integration
- Webhook handling
