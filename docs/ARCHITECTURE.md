# DataDoctor.AI Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Python SDK │  │   REST API   │  │   Web UI     │         │
│  │   Client     │  │   (cURL)     │  │   (Future)   │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                 │                 │                  │
└─────────┼─────────────────┼─────────────────┼──────────────────┘
          │                 │                 │
          └─────────────────┼─────────────────┘
                           │
                    HTTP/HTTPS
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                    API Gateway Layer                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐    │
│  │             FastAPI Application                        │    │
│  │                 (server.py)                            │    │
│  └───────────────┬────────────────────────────────────────┘    │
│                  │                                              │
│  ┌───────────────▼──────────────┐   ┌──────────────────────┐  │
│  │   Middleware Stack           │   │   OpenAPI/Swagger    │  │
│  ├──────────────────────────────┤   │   Documentation      │  │
│  │ • CORS                       │   └──────────────────────┘  │
│  │ • Authentication (API Keys)  │                              │
│  │ • Rate Limiting              │                              │
│  │ • Error Handling             │                              │
│  └──────────────────────────────┘                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  File Upload │  │ Deduplication│  │    Admin     │
│   Endpoint   │  │   Endpoint   │  │   Endpoint   │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       └─────────────────┼─────────────────┘
                        │
┌───────────────────────▼──────────────────────────────────────┐
│                  Business Logic Layer                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           CRMCleaner Core Engine                    │   │
│  │              (cleaner.py)                           │   │
│  └───────────────┬─────────────────────────────────────┘   │
│                  │                                          │
│  ┌───────────────▼──────────────┐                          │
│  │   Deduplication Algorithms   │                          │
│  ├──────────────────────────────┤                          │
│  │ • Pairwise Fuzzy Matching    │                          │
│  │ • Optimized Blocking         │                          │
│  │ • AI Embeddings + ANN        │                          │
│  └──────────────────────────────┘                          │
│                                                              │
│  ┌──────────────────────────────┐                          │
│  │   Data Quality Scoring       │                          │
│  ├──────────────────────────────┤                          │
│  │ • Completeness               │                          │
│  │ • Uniqueness                 │                          │
│  │ • Consistency                │                          │
│  └──────────────────────────────┘                          │
│                                                              │
│  ┌──────────────────────────────┐                          │
│  │   Smart Merging              │                          │
│  ├──────────────────────────────┤                          │
│  │ • Field prioritization       │                          │
│  │ • Conflict resolution        │                          │
│  │ • History tracking           │                          │
│  └──────────────────────────────┘                          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Pandas     │  │  RapidFuzz   │  │   OpenAI     │
│   DataFrames │  │  Fuzzy Match │  │   (Optional) │
└──────────────┘  └──────────────┘  └──────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Storage Layer                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │  File System │  │   In-Memory  │  │   Future: DB    │  │
│  │  (uploads/)  │  │   (jobs,     │  │  (PostgreSQL)   │  │
│  │              │  │    API keys) │  │                 │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Client Layer

**Python SDK (`datadoctor/sdk/client.py`)**
- High-level API wrapper
- Automatic retries and error handling
- Progress tracking
- Context manager support

**REST API Clients**
- cURL, Postman, etc.
- Any HTTP client
- Language-agnostic

### 2. API Gateway

**FastAPI Application (`datadoctor/api/server.py`)**
- RESTful endpoints
- Request validation (Pydantic)
- Response serialization
- Auto-generated OpenAPI docs

**Authentication (`datadoctor/api/auth.py`)**
- API key generation
- Header-based auth (`X-API-Key`)
- Master key for admin ops
- Key verification

**Rate Limiter (`datadoctor/api/rate_limiter.py`)**
- Per-key tracking
- Sliding windows
- Configurable limits
- Usage statistics

### 3. Business Logic

**CRMCleaner (`datadoctor/core/cleaner.py`)**
- Main cleaning engine
- Multiple algorithms
- Quality scoring
- AI integration

**Deduplication Methods:**

1. **Pairwise** - O(n²) comparison
   - Best for: < 1,000 records
   - Uses: Token-set fuzzy matching

2. **Blocking** - O(n × k) where k << n
   - Best for: Most use cases
   - Blocks by: Email domain, phone, name keys
   - 10-100x faster than pairwise

3. **Embeddings** - O(n log n) with ANN
   - Best for: Complex matching
   - Uses: Neural embeddings + Annoy index
   - Most accurate but slowest

### 4. Storage

**Current (MVP):**
- File system for uploads
- In-memory for jobs/keys
- Ephemeral (restarts clear state)

**Future (Production):**
- PostgreSQL for persistence
- Redis for distributed rate limiting
- S3/blob storage for files

## Request Flow

### Example: Deduplication Request

```
1. Client sends POST /v1/deduplicate
   ↓
2. API Gateway validates request
   ↓
3. Auth middleware checks API key
   ↓
4. Rate limiter checks quota
   ↓
5. Endpoint handler creates job
   ↓
6. Background task processes:
   a. Load CSV with pandas
   b. Run blocking algorithm
   c. Score data quality
   d. Generate merge plan
   e. Save results
   ↓
7. Response returned to client
   ↓
8. (Optional) Webhook notification sent
```

## Data Flow

```
Input CSV
    │
    ▼
┌─────────────────┐
│  Load & Parse   │  pandas.read_csv()
│  Normalize cols │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Build Blocks   │  Email domain, phone, name keys
│  (if blocking)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Find Pairs     │  Fuzzy matching within blocks
│  Score matches  │  rapidfuzz.token_set_ratio()
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Quality Score  │  Completeness + Uniqueness + Consistency
│  Each record    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Merge Plan     │  List of (i, j, score) pairs
│  (no changes)   │  Saved as JSON
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Apply Merges   │  User approves → merge duplicates
│  (on demand)    │  Export cleaned CSV
└─────────────────┘
```

## Scalability

### Current Limitations
- In-memory storage (not distributed)
- Single server instance
- File system uploads
- Synchronous blocking algos

### Scaling Strategies

**Horizontal Scaling:**
```
Load Balancer
     │
     ├─── API Server 1
     ├─── API Server 2
     └─── API Server 3
            │
            ▼
       Shared Storage
    (PostgreSQL + Redis)
```

**Async Processing:**
```
API Server → Job Queue (Celery/RQ)
                 │
                 ▼
            Worker Pool
          ┌──────┼──────┐
          ▼      ▼      ▼
       Worker1 Worker2 Worker3
```

**Microservices (Future):**
```
┌──────────────┐
│ API Gateway  │
└──────┬───────┘
       │
   ┌───┼───┬───────┐
   │   │   │       │
   ▼   ▼   ▼       ▼
┌────┐ │ ┌────┐ ┌────┐
│File│ │ │Ded │ │Qual│
│Mgr │ │ │upe │ │ity│
└────┘ │ └────┘ └────┘
       ▼
   ┌────────┐
   │AI/ML   │
   │Service │
   └────────┘
```

## Security

### Current
- API key authentication
- Rate limiting
- Input validation
- File size limits
- CORS configuration

### Production Additions
- HTTPS/TLS encryption
- API key rotation
- Audit logging
- IP whitelisting
- Request signing (HMAC)
- Webhook signature verification
- SQL injection prevention (parameterized queries)
- DoS protection

## Monitoring & Observability

### Metrics to Track
- Request rate (per endpoint)
- Response times (p50, p95, p99)
- Error rates (4xx, 5xx)
- Queue depth (async jobs)
- Cache hit rate
- Deduplication accuracy

### Logging Strategy
```python
# Structured logging
{
  "timestamp": "2025-10-11T12:00:00Z",
  "level": "INFO",
  "event": "deduplication_complete",
  "user_id": "user123",
  "file_id": "abc123",
  "duplicates_found": 47,
  "duration_ms": 1523
}
```

### Health Checks
- `/health` - Basic liveness
- Database connectivity
- External service availability (OpenAI)
- Disk space
- Memory usage

## Deployment Architectures

### Development
```
Local Machine
├── Python 3.10
├── SQLite (future)
└── File system storage
```

### Docker Compose
```
docker-compose.yml
├── datadoctor-api (app)
├── redis (caching)
└── postgres (storage)
```

### Kubernetes
```
Ingress (HTTPS)
    │
    ▼
Service (LoadBalancer)
    │
    ▼
Deployment (3 replicas)
├── Pod 1 (API)
├── Pod 2 (API)
└── Pod 3 (API)
    │
    ▼
StatefulSet
├── PostgreSQL
└── Redis
    │
    ▼
PersistentVolume
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| API Framework | FastAPI | High-performance async API |
| Validation | Pydantic | Request/response validation |
| Data Processing | pandas | CSV manipulation |
| Fuzzy Matching | RapidFuzz | Fast string comparison |
| Embeddings | sentence-transformers | Neural text embeddings |
| ANN Search | Annoy | Approximate nearest neighbors |
| AI | OpenAI | Smart suggestions |
| Auth | Custom | API key system |
| Rate Limiting | Custom | In-memory (future: Redis) |
| Server | Uvicorn | ASGI server |
| Container | Docker | Deployment |
| Orchestration | Docker Compose / K8s | Multi-container |

## API Versioning

Current: **v1**

Future versions will maintain backward compatibility:
```
/v1/upload  → Current version
/v2/upload  → Future enhanced version
```

Breaking changes will result in new major version.

## Error Handling Strategy

```python
try:
    result = process_file(file_id)
except FileNotFoundError:
    raise HTTPException(404, "File not found")
except DuplicateError as e:
    raise HTTPException(400, str(e))
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise HTTPException(500, "Internal server error")
```

All errors return consistent JSON:
```json
{
  "detail": "Error message here"
}
```

## Performance Considerations

### Optimization Strategies

1. **Blocking** - Reduces comparisons from O(n²) to O(n × k)
2. **Batch Processing** - Group operations
3. **Lazy Loading** - Load data on demand
4. **Caching** - Cache computed scores
5. **Async I/O** - Non-blocking operations
6. **Connection Pooling** - Reuse DB connections

### Benchmarks

| Records | Method | Time | Memory |
|---------|--------|------|--------|
| 1K | Pairwise | 2s | 50MB |
| 1K | Blocking | 0.5s | 45MB |
| 10K | Pairwise | 180s | 500MB |
| 10K | Blocking | 8s | 150MB |
| 100K | Blocking | 90s | 800MB |

---

**Architecture Version:** 1.0
**Last Updated:** 2025-10-11
