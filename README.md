# DataDoctor.AI - AI-Powered CRM Data Cleaning API

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)

**Production-ready API and Python SDK for AI-powered CRM data deduplication and cleaning.**

Transform messy CRM data into clean, deduplicated records using advanced fuzzy matching, blocking algorithms, and optional AI embeddings. Built for CRM platforms, developers, and data teams.

🌐 **[View Live Demo](https://yourusername.github.io/DoctorAI/pitch_website.html)** | 📖 **[API Docs](http://localhost:8000/docs)** | 🚀 **[Quick Start](#quick-start)**

---

## ✨ Features

- **Smart Duplicate Detection** - Multiple algorithms: fuzzy matching, blocking, and AI embeddings
- **Data Quality Scoring** - Comprehensive health metrics for completeness, uniqueness, and consistency
- **AI-Powered Suggestions** - Optional OpenAI integration for intelligent data fixes
- **RESTful API** - Production-ready FastAPI server with authentication and rate limiting
- **Python SDK** - Simple client library for easy integration
- **Async Processing** - Handle large datasets with background jobs and webhooks
- **Docker Ready** - One-command deployment with Docker Compose
- **CRM Platform Support** - Integrations for Salesforce, HubSpot, Pipedrive, and more

---

## 🚀 Quick Start

### 1. Start the API Server

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/DataDoctorAI.git
cd DataDoctorAI

# Install dependencies
pip install -r requirements.txt

# Start server
python start_server.py
```

The API will be available at `http://localhost:8000`

Visit `http://localhost:8000/docs` for interactive API documentation.

### 2. Use Python SDK

```python
from datadoctor import DataDoctorClient

# Initialize client
client = DataDoctorClient(
    api_key="demo",
    base_url="http://localhost:8000"
)

# Clean a CSV file (one line!)
client.clean_file(
    input_path="messy_crm_data.csv",
    output_path="cleaned_data.csv",
    threshold=85
)
```

### 3. Try the API

```bash
# Health check
curl http://localhost:8000/health

# Upload file
curl -X POST http://localhost:8000/v1/upload \
  -F "file=@messy_data.csv"

# Run deduplication
curl -X POST http://localhost:8000/v1/deduplicate \
  -H "Content-Type: application/json" \
  -d '{"file_id": "abc123", "threshold": 85}'
```

---

## 📖 Documentation

- **[Getting Started](GETTING_STARTED.md)** - Complete setup & testing guide
- **[API Documentation](docs/API_DOCUMENTATION.md)** - Full API reference
- **[Integration Guide](docs/INTEGRATION_GUIDE.md)** - CRM integration examples
- **[Architecture](docs/ARCHITECTURE.md)** - System design & architecture
- **[Deployment Guide](DEPLOYMENT_GUIDE.md)** - Hosting & deployment options

---

## 💡 Use Cases

- **CRM Data Cleanup** - Deduplicate Salesforce, HubSpot, or Pipedrive contacts
- **Data Migration** - Clean data before importing to new systems
- **Data Quality Monitoring** - Regular health checks on CRM data
- **Merge & Acquisition** - Combine and clean datasets from multiple sources
- **Compliance** - Ensure data quality for GDPR/compliance requirements

---

## 🏗️ Architecture

```
datadoctor/
├── api/              # FastAPI server & endpoints
│   ├── server.py     # Main API application
│   ├── auth.py       # Authentication middleware
│   ├── config.py     # Configuration settings
│   └── rate_limiter.py
├── core/             # Core data cleaning logic
│   └── cleaner.py    # CRM cleaning algorithms
├── sdk/              # Python SDK
│   └── client.py     # API client library
└── __init__.py       # Package entry point
```

---

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/v1/upload` | POST | Upload CSV file |
| `/v1/analyze` | POST | Analyze data quality |
| `/v1/deduplicate` | POST | Run duplicate detection |
| `/v1/apply` | POST | Apply merges and download cleaned file |
| `/v1/jobs/{job_id}` | GET | Get job status |
| `/v1/rate-limit` | GET | Check rate limit usage |

---

## 📊 Performance

Benchmarks on commodity hardware (Intel i7, 16GB RAM):

| Dataset Size | Method | Time | Duplicates Found |
|-------------|--------|------|------------------|
| 1,000 records | Pairwise | 2s | 47 |
| 1,000 records | Blocking | 0.5s | 47 |
| 10,000 records | Blocking | 8s | 523 |
| 10,000 records | Embedding | 15s | 531 |
| 100,000 records | Blocking | 90s | 5,247 |

---

## 🐳 Docker Deployment

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## 🌐 Hosting Options

### GitHub Pages (Free - Pitch Website)
```bash
# Already set up! Just enable in repo settings
Settings → Pages → Source: main branch
```

Your pitch will be live at: `https://YOUR_USERNAME.github.io/DataDoctorAI/pitch_website.html`

### Render.com (Free - API)
See [DEPLOY_NOW.md](DEPLOY_NOW.md) for 5-minute deployment guide.

---

## 💰 Business Model

### Pricing Tiers

- **Starter** - $99/month - 10,000 records/month
- **Professional** - $299/month - 100,000 records/month
- **Enterprise** - Custom - Unlimited records

### Revenue Streams

1. SaaS subscription
2. API usage licensing
3. CRM marketplace (Salesforce, HubSpot)
4. White-label licensing

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [pandas](https://pandas.pydata.org/) - Data manipulation
- [rapidfuzz](https://github.com/maxbachmann/RapidFuzz) - Fast fuzzy matching
- [sentence-transformers](https://www.sbert.net/) - Embeddings (optional)
- [Annoy](https://github.com/spotify/annoy) - Approximate nearest neighbors (optional)

---

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/DataDoctorAI/issues)
- **Email**: support@datadoctor.ai

---

## 🎉 Quick Links

- 🌐 [Live Demo](https://YOUR_USERNAME.github.io/DataDoctorAI/pitch_website.html)
- 📖 [API Docs](http://localhost:8000/docs)
- 🚀 [Getting Started](GETTING_STARTED.md)
- 📊 [Examples](examples/)
- 🐳 [Docker Guide](DEPLOYMENT_GUIDE.md#docker-deployment)

---

**Made with ❤️ for data teams everywhere**

⭐ Star this repo if you find it helpful!
