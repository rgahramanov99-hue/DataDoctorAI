"""server.py

Minimal FastAPI server to expose the crm_cleaner pipeline as a local API.

Endpoints:
- POST /upload : upload a CSV file
- POST /run    : run dedupe (pairwise|blocking) and return merge plan (no auto-merge)
- POST /apply  : apply approved merges and return cleaned CSV

This keeps automatic destructive actions behind an explicit apply step.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
import shutil
import os
from typing import List, Optional
import uuid

import crm_cleaner

app = FastAPI(title="CRM Cleaner API")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class RunRequest(BaseModel):
    filename: str
    dedupe_method: Optional[str] = "blocking"  # 'pairwise'|'blocking'|'embedding'
    threshold: Optional[int] = 85


class ApplyRequest(BaseModel):
    filename: str
    approved_pairs: Optional[List[List[int]]] = None  # list of [i, j]
    apply_all: Optional[bool] = False


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    dest = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}_{file.filename}")
    with open(dest, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filename": os.path.basename(dest)}


@app.post("/run")
def run(req: RunRequest):
    path = os.path.join(UPLOAD_DIR, req.filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")

    # load
    df = crm_cleaner.load_csv(path)

    # choose dedupe method
    if req.dedupe_method == "blocking":
        dup_pairs = crm_cleaner.optimized_find_duplicates(df, threshold=req.threshold)
    elif req.dedupe_method == "embedding":
        # embedding-based requires extra deps and API keys, try to call if available
        try:
            dup_pairs = crm_cleaner.embedding_find_duplicates(df, threshold=req.threshold)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Embedding dedupe not available: {e}")
    else:
        dup_pairs = crm_cleaner.find_duplicates(df, threshold=req.threshold)

    scored = crm_cleaner.compute_quality_scores(df)

    # prepare merge plan (do not modify data yet)
    merge_plan = []
    for i, j, score in dup_pairs:
        merge_plan.append({
            "score": int(score),
            "i": int(i),
            "j": int(j),
            "i_record": scored.iloc[i].to_dict(),
            "j_record": scored.iloc[j].to_dict(),
        })

    # save merge_plan artifact for possible apply step
    plan_path = os.path.join(UPLOAD_DIR, req.filename + ".merge_plan.json")
    with open(plan_path, "w", encoding="utf-8") as f:
        import json as _json

        _json.dump(merge_plan, f, ensure_ascii=False, indent=2)

    return JSONResponse({"merge_plan_count": len(merge_plan), "merge_plan_path": os.path.basename(plan_path)})


@app.post("/apply")
def apply(req: ApplyRequest):
    path = os.path.join(UPLOAD_DIR, req.filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")

    df = crm_cleaner.load_csv(path)

    plan_path = path + ".merge_plan.json"
    import json as _json

    if not os.path.exists(plan_path):
        raise HTTPException(status_code=404, detail="Merge plan not found. Run /run first.")

    with open(plan_path, "r", encoding="utf-8") as f:
        merge_plan = _json.load(f)

    # determine which pairs to apply
    if req.apply_all:
        pairs_to_apply = [(int(p["i"]), int(p["j"])) for p in merge_plan]
    elif req.approved_pairs:
        pairs_to_apply = [(int(a[0]), int(a[1])) for a in req.approved_pairs]
    else:
        raise HTTPException(status_code=400, detail="No approved_pairs provided and apply_all is false")

    # convert to format expected by merge_duplicates (i,j,score)
    # find scores from merge_plan when available
    score_map = {(int(p["i"]), int(p["j"])): int(p.get("score", 100)) for p in merge_plan}
    dup_pairs = [(i, j, score_map.get((i, j), 100)) for (i, j) in pairs_to_apply]

    merged_df = crm_cleaner.merge_duplicates(df, dup_pairs)

    out_path = path + ".cleaned.csv"
    crm_cleaner.save_csv(merged_df, out_path)

    return FileResponse(out_path, media_type="text/csv", filename=os.path.basename(out_path))


@app.get("/health")
def health():
    return {"status": "ok"}
