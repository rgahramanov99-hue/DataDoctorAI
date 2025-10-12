"""Enhanced FastAPI server for DataDoctor.AI API.

Production-ready API with authentication, rate limiting, webhooks, and comprehensive error handling.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, BackgroundTasks, status
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import shutil
import os
from typing import List, Optional, Dict, Any
import uuid
import asyncio
from datetime import datetime
import json as _json

from datadoctor.core.cleaner import CRMCleaner
from datadoctor.api.config import settings
from datadoctor.api.auth import get_api_key, generate_api_key, add_api_key
from datadoctor.api.rate_limiter import check_rate_limit, rate_limiter

# Create upload directory
os.makedirs(settings.upload_dir, exist_ok=True)

# FastAPI app initialization
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware
if settings.cors_enabled:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


# Request/Response Models
class JobStatus(BaseModel):
    """Job status response model."""
    job_id: str
    status: str = Field(..., description="pending, processing, completed, failed")
    created_at: str
    updated_at: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class UploadResponse(BaseModel):
    """File upload response model."""
    filename: str
    file_id: str
    size_bytes: int
    uploaded_at: str


class RunRequest(BaseModel):
    """Run deduplication request model."""
    file_id: str = Field(..., description="File ID from upload response")
    dedupe_method: Optional[str] = Field("blocking", description="pairwise, blocking, or embedding")
    threshold: Optional[int] = Field(85, ge=0, le=100, description="Similarity threshold (0-100)")
    fields_for_dedupe: Optional[List[str]] = Field(None, description="Fields to use for deduplication")
    async_processing: Optional[bool] = Field(False, description="Process asynchronously")
    webhook_url: Optional[str] = Field(None, description="Webhook URL for async job completion")


class ApplyRequest(BaseModel):
    """Apply merges request model."""
    file_id: str
    job_id: Optional[str] = None
    approved_pairs: Optional[List[List[int]]] = Field(None, description="List of [i, j] index pairs to merge")
    apply_all: Optional[bool] = Field(False, description="Apply all suggested merges")
    output_format: Optional[str] = Field("csv", description="csv or json")


class AnalyzeRequest(BaseModel):
    """Data quality analysis request."""
    file_id: str
    important_fields: Optional[List[str]] = None


class APIKeyRequest(BaseModel):
    """API key generation request."""
    user_id: str
    name: Optional[str] = "API Key"


class APIKeyResponse(BaseModel):
    """API key generation response."""
    api_key: str
    user_id: str
    name: str
    created_at: str
    message: str = "Store this key securely - it won't be shown again"


class RateLimitResponse(BaseModel):
    """Rate limit status response."""
    requests_this_minute: int
    requests_this_hour: int
    limit_per_minute: int
    limit_per_hour: int
    minute_remaining: int
    hour_remaining: int


class FeedbackRequest(BaseModel):
    """Demo feedback submission model."""
    name: str
    email: str
    company: Optional[str] = None
    crm: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    feedback: str
    interested: bool = False


class FeedbackResponse(BaseModel):
    """Feedback response model."""
    id: str
    name: str
    email: str
    company: Optional[str]
    crm: Optional[str]
    rating: int
    feedback: str
    interested: bool
    timestamp: str


# In-memory job store (use database in production)
JOBS: Dict[str, Dict[str, Any]] = {}

# In-memory feedback store (use database in production)
FEEDBACK_STORE: List[Dict[str, Any]] = []


# Helper functions
def get_file_path(file_id: str) -> str:
    """Get full file path from file ID."""
    # Find file in upload directory matching the file_id prefix
    for filename in os.listdir(settings.upload_dir):
        if filename.startswith(file_id):
            return os.path.join(settings.upload_dir, filename)
    raise HTTPException(status_code=404, detail=f"File not found: {file_id}")


def create_job(file_id: str, job_type: str) -> str:
    """Create a new processing job."""
    job_id = f"job_{uuid.uuid4().hex[:16]}"
    JOBS[job_id] = {
        "job_id": job_id,
        "file_id": file_id,
        "type": job_type,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "result": None,
        "error": None
    }
    return job_id


def update_job(job_id: str, status: str, result: Any = None, error: str = None) -> None:
    """Update job status."""
    if job_id in JOBS:
        JOBS[job_id]["status"] = status
        JOBS[job_id]["updated_at"] = datetime.utcnow().isoformat()
        if result is not None:
            JOBS[job_id]["result"] = result
        if error is not None:
            JOBS[job_id]["error"] = error


async def send_webhook(url: str, payload: dict) -> None:
    """Send webhook notification (async)."""
    if not url or not settings.webhook_enabled:
        return

    try:
        import httpx
        async with httpx.AsyncClient() as client:
            await client.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10.0
            )
    except Exception as e:
        print(f"Webhook delivery failed: {e}")


async def process_deduplication_job(
    job_id: str,
    file_path: str,
    dedupe_method: str,
    threshold: int,
    fields_for_dedupe: Optional[List[str]],
    webhook_url: Optional[str]
) -> None:
    """Background task to process deduplication."""
    try:
        update_job(job_id, "processing")

        cleaner = CRMCleaner(openai_api_key=settings.openai_api_key)
        df = cleaner.load_csv(file_path)

        # Run deduplication
        if dedupe_method == "blocking":
            dup_pairs = cleaner.optimized_find_duplicates(df, fields_for_dedupe, threshold)
        elif dedupe_method == "embedding":
            dup_pairs = cleaner.embedding_find_duplicates(df, fields_for_dedupe, threshold)
        else:
            dup_pairs = cleaner.find_duplicates(df, fields_for_dedupe, threshold)

        scored = cleaner.compute_quality_scores(df)

        # Prepare merge plan
        merge_plan = []
        for i, j, score in dup_pairs:
            merge_plan.append({
                "score": int(score),
                "i": int(i),
                "j": int(j),
                "i_record": scored.iloc[i].to_dict(),
                "j_record": scored.iloc[j].to_dict(),
            })

        # Save merge plan
        plan_path = file_path + f".{job_id}.merge_plan.json"
        with open(plan_path, "w", encoding="utf-8") as f:
            _json.dump(merge_plan, f, ensure_ascii=False, indent=2)

        result = {
            "duplicates_found": len(dup_pairs),
            "merge_plan_count": len(merge_plan),
            "total_records": len(df),
            "data_quality": {
                "clean": int((scored["data_health_status"] == "clean").sum()),
                "needs_fix": int((scored["data_health_status"] == "needs_fix").sum()),
                "poor": int((scored["data_health_status"] == "poor").sum()),
            },
            "merge_plan_path": os.path.basename(plan_path)
        }

        update_job(job_id, "completed", result=result)

        # Send webhook if configured
        if webhook_url:
            await send_webhook(webhook_url, {
                "job_id": job_id,
                "status": "completed",
                "result": result
            })

    except Exception as e:
        error_msg = str(e)
        update_job(job_id, "failed", error=error_msg)

        if webhook_url:
            await send_webhook(webhook_url, {
                "job_id": job_id,
                "status": "failed",
                "error": error_msg
            })


# API Endpoints
@app.get("/", tags=["General"])
async def root():
    """API root endpoint - redirects to pitch website."""
    from fastapi.responses import FileResponse
    import os

    # Try to serve pitch_website.html from root directory
    pitch_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "pitch_website.html")
    if os.path.exists(pitch_file):
        return FileResponse(pitch_file, media_type="text/html")

    # Fallback to API info
    return {
        "service": "DataDoctor.AI API",
        "version": settings.api_version,
        "status": "operational",
        "docs": "/docs",
        "redoc": "/redoc",
        "pitch": "/pitch",
        "demo": "/demo"
    }


@app.get("/health", tags=["General"])
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.api_version
    }


@app.post("/v1/upload", response_model=UploadResponse, tags=["Files"])
async def upload_file(
    file: UploadFile = File(...),
    api_key: str = Depends(get_api_key),
    _rate_limit: None = Depends(check_rate_limit)
):
    """Upload a CSV file for processing.

    Returns a file_id that can be used in subsequent API calls.
    """
    # Validate file extension
    if not any(file.filename.lower().endswith(ext) for ext in settings.allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail=f"Only {', '.join(settings.allowed_extensions)} files are supported"
        )

    # Generate file ID
    file_id = uuid.uuid4().hex[:16]
    dest = os.path.join(settings.upload_dir, f"{file_id}_{file.filename}")

    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    max_size_bytes = settings.max_upload_size_mb * 1024 * 1024
    if file_size > max_size_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {settings.max_upload_size_mb}MB"
        )

    # Save file
    with open(dest, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return UploadResponse(
        filename=file.filename,
        file_id=file_id,
        size_bytes=file_size,
        uploaded_at=datetime.utcnow().isoformat()
    )


@app.post("/v1/analyze", tags=["Analysis"])
async def analyze_data_quality(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(get_api_key),
    _rate_limit: None = Depends(check_rate_limit)
):
    """Analyze data quality of uploaded CSV file.

    Returns quality scores and statistics without performing deduplication.
    """
    file_path = get_file_path(request.file_id)

    cleaner = CRMCleaner(openai_api_key=settings.openai_api_key)
    df = cleaner.load_csv(file_path)
    scored = cleaner.compute_quality_scores(df, request.important_fields)

    return {
        "file_id": request.file_id,
        "total_records": len(df),
        "columns": list(df.columns),
        "data_quality_summary": {
            "average_score": float(scored["data_health_score"].mean()),
            "clean": int((scored["data_health_status"] == "clean").sum()),
            "needs_fix": int((scored["data_health_status"] == "needs_fix").sum()),
            "poor": int((scored["data_health_status"] == "poor").sum()),
        },
        "quality_metrics": {
            "avg_completeness": float(scored["_completeness"].mean()),
            "avg_uniqueness": float(scored["_uniqueness"].mean()),
            "avg_consistency": float(scored["_consistency"].mean()),
        }
    }


@app.post("/v1/deduplicate", tags=["Deduplication"])
async def run_deduplication(
    request: RunRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(get_api_key),
    _rate_limit: None = Depends(check_rate_limit)
):
    """Run duplicate detection on uploaded CSV file.

    Can run synchronously or asynchronously. Returns a merge plan without modifying the original data.
    """
    file_path = get_file_path(request.file_id)

    # Create job
    job_id = create_job(request.file_id, "deduplication")

    if request.async_processing:
        # Process in background
        background_tasks.add_task(
            process_deduplication_job,
            job_id,
            file_path,
            request.dedupe_method,
            request.threshold,
            request.fields_for_dedupe,
            request.webhook_url
        )

        return {
            "job_id": job_id,
            "status": "pending",
            "message": "Processing started. Use /v1/jobs/{job_id} to check status.",
            "async": True
        }

    # Process synchronously
    await process_deduplication_job(
        job_id,
        file_path,
        request.dedupe_method,
        request.threshold,
        request.fields_for_dedupe,
        None
    )

    return {
        "job_id": job_id,
        "status": JOBS[job_id]["status"],
        "result": JOBS[job_id]["result"],
        "async": False
    }


@app.post("/v1/apply", tags=["Deduplication"])
async def apply_deduplication(
    request: ApplyRequest,
    api_key: str = Depends(get_api_key),
    _rate_limit: None = Depends(check_rate_limit)
):
    """Apply approved merges and download cleaned CSV.

    Requires either a job_id from /v1/deduplicate or manually specified approved_pairs.
    """
    file_path = get_file_path(request.file_id)

    cleaner = CRMCleaner(openai_api_key=settings.openai_api_key)
    df = cleaner.load_csv(file_path)

    # Load merge plan
    if request.job_id:
        plan_path = file_path + f".{request.job_id}.merge_plan.json"
    else:
        # Look for any merge plan for this file
        plan_files = [f for f in os.listdir(settings.upload_dir) if f.startswith(request.file_id) and "merge_plan.json" in f]
        if not plan_files:
            raise HTTPException(status_code=404, detail="Merge plan not found. Run /v1/deduplicate first.")
        plan_path = os.path.join(settings.upload_dir, plan_files[0])

    if not os.path.exists(plan_path):
        raise HTTPException(status_code=404, detail="Merge plan not found. Run /v1/deduplicate first.")

    with open(plan_path, "r", encoding="utf-8") as f:
        merge_plan = _json.load(f)

    # Determine which pairs to apply
    if request.apply_all:
        pairs_to_apply = [(int(p["i"]), int(p["j"])) for p in merge_plan]
    elif request.approved_pairs:
        pairs_to_apply = [(int(a[0]), int(a[1])) for a in request.approved_pairs]
    else:
        raise HTTPException(status_code=400, detail="No approved_pairs provided and apply_all is false")

    # Convert to format expected by merge_duplicates
    score_map = {(int(p["i"]), int(p["j"])): int(p.get("score", 100)) for p in merge_plan}
    dup_pairs = [(i, j, score_map.get((i, j), 100)) for (i, j) in pairs_to_apply]

    merged_df = cleaner.merge_duplicates(df, dup_pairs)

    # Save cleaned file
    out_path = file_path + f".cleaned.{request.output_format}"
    if request.output_format == "csv":
        cleaner.save_csv(merged_df, out_path)
        return FileResponse(
            out_path,
            media_type="text/csv",
            filename=f"cleaned_{request.file_id}.csv"
        )
    else:  # json
        merged_df.to_json(out_path, orient="records", indent=2)
        return FileResponse(
            out_path,
            media_type="application/json",
            filename=f"cleaned_{request.file_id}.json"
        )


@app.get("/v1/jobs/{job_id}", response_model=JobStatus, tags=["Jobs"])
async def get_job_status(
    job_id: str,
    api_key: str = Depends(get_api_key),
    _rate_limit: None = Depends(check_rate_limit)
):
    """Get status of a processing job."""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")

    return JOBS[job_id]


@app.get("/v1/rate-limit", response_model=RateLimitResponse, tags=["General"])
async def get_rate_limit_status(
    api_key: str = Depends(get_api_key)
):
    """Get current rate limit usage for your API key."""
    return rate_limiter.get_usage(api_key)


@app.post("/v1/admin/api-keys", response_model=APIKeyResponse, tags=["Admin"])
async def create_api_key(
    request: APIKeyRequest,
    api_key: str = Depends(get_api_key)
):
    """Create a new API key (admin only).

    Requires master API key for authentication.
    """
    # Only allow with master key
    if api_key != settings.master_api_key:
        raise HTTPException(status_code=403, detail="Admin access required")

    new_key = generate_api_key()
    add_api_key(new_key, request.user_id, request.name)

    return APIKeyResponse(
        api_key=new_key,
        user_id=request.user_id,
        name=request.name,
        created_at=datetime.utcnow().isoformat()
    )


@app.post("/v1/feedback", response_model=FeedbackResponse, tags=["Feedback"])
async def submit_feedback(request: FeedbackRequest):
    """Submit demo feedback (public endpoint, no auth required)."""
    feedback_id = f"fb_{uuid.uuid4().hex[:16]}"
    timestamp = datetime.utcnow().isoformat()

    feedback_data = {
        "id": feedback_id,
        "name": request.name,
        "email": request.email,
        "company": request.company,
        "crm": request.crm,
        "rating": request.rating,
        "feedback": request.feedback,
        "interested": request.interested,
        "timestamp": timestamp
    }

    FEEDBACK_STORE.append(feedback_data)

    return FeedbackResponse(**feedback_data)


@app.get("/v1/feedback", response_model=List[FeedbackResponse], tags=["Feedback"])
async def get_all_feedback(
    api_key: str = Depends(get_api_key)
):
    """Get all feedback submissions (requires authentication).

    Returns all feedback sorted by newest first.
    """
    # Sort by timestamp (newest first)
    sorted_feedback = sorted(
        FEEDBACK_STORE,
        key=lambda x: x['timestamp'],
        reverse=True
    )

    return [FeedbackResponse(**fb) for fb in sorted_feedback]


@app.delete("/v1/feedback/{feedback_id}", tags=["Feedback"])
async def delete_feedback(
    feedback_id: str,
    api_key: str = Depends(get_api_key)
):
    """Delete a specific feedback entry (requires authentication)."""
    global FEEDBACK_STORE

    # Only allow with master key
    if api_key != settings.master_api_key:
        raise HTTPException(status_code=403, detail="Admin access required")

    initial_count = len(FEEDBACK_STORE)
    FEEDBACK_STORE = [fb for fb in FEEDBACK_STORE if fb["id"] != feedback_id]

    if len(FEEDBACK_STORE) == initial_count:
        raise HTTPException(status_code=404, detail="Feedback not found")

    return {"message": "Feedback deleted successfully", "id": feedback_id}


@app.delete("/v1/feedback", tags=["Feedback"])
async def clear_all_feedback(
    api_key: str = Depends(get_api_key)
):
    """Clear all feedback (requires master API key)."""
    global FEEDBACK_STORE

    # Only allow with master key
    if api_key != settings.master_api_key:
        raise HTTPException(status_code=403, detail="Admin access required")

    count = len(FEEDBACK_STORE)
    FEEDBACK_STORE = []

    return {"message": f"Cleared {count} feedback entries"}


@app.get("/pitch", tags=["Website"])
async def serve_pitch():
    """Serve the pitch website."""
    import os
    pitch_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "pitch_website.html")
    if os.path.exists(pitch_file):
        return FileResponse(pitch_file, media_type="text/html")
    raise HTTPException(status_code=404, detail="Pitch website not found")


@app.get("/demo", tags=["Website"])
async def serve_demo():
    """Serve the demo app."""
    import os
    demo_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "demo_app.html")
    if os.path.exists(demo_file):
        return FileResponse(demo_file, media_type="text/html")
    raise HTTPException(status_code=404, detail="Demo app not found")


# Server startup function
def start_server():
    """Start the API server."""
    import uvicorn
    uvicorn.run(
        "datadoctor.api.server:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )


if __name__ == "__main__":
    start_server()
