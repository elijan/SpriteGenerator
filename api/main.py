import os
import uuid
import json
from typing import List, Optional
from dotenv import load_dotenv
load_dotenv()  # must be before any module that reads os.environ at import time

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from pydantic import BaseModel

from api.database import create_db, get_session
from api.models import Asset, Job, JobResult
from api.s3_utils import upload_bytes
from api.tasks import run_pipeline

app = FastAPI(title="SpriteGen API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ASSETS_DIR = os.environ.get("ASSETS_DIR", "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


@app.on_event("startup")
def startup():
    create_db()


# ---------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------

@app.post("/api/assets")
async def upload_asset(file: UploadFile = File(...), session: Session = Depends(get_session)):
    data = await file.read()
    uid = str(uuid.uuid4())[:8]
    filename = f"{uid}_{file.filename}"

    local_path = os.path.join(ASSETS_DIR, filename)
    with open(local_path, "wb") as f:
        f.write(data)

    s3_url = upload_bytes(data, f"assets/{filename}", file.content_type or "image/png")

    asset = Asset(name=file.filename, local_path=local_path, s3_url=s3_url)
    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


@app.get("/api/assets")
def list_assets(session: Session = Depends(get_session)):
    return session.exec(select(Asset).order_by(Asset.created_at.desc())).all()


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------

class CreateJobRequest(BaseModel):
    asset_id: int
    style_prompt: Optional[str] = None
    directions: List[str] = ["E"]


@app.post("/api/jobs")
def create_job(req: CreateJobRequest, session: Session = Depends(get_session)):
    asset = session.get(Asset, req.asset_id)
    if not asset:
        raise HTTPException(404, "Asset not found")

    job = Job(
        asset_id=req.asset_id,
        style_prompt=req.style_prompt,
        directions=json.dumps(req.directions),
    )
    session.add(job)
    session.commit()
    session.refresh(job)

    run_pipeline.delay(job.id)
    return job


@app.get("/api/jobs")
def list_jobs(session: Session = Depends(get_session)):
    return session.exec(select(Job).order_by(Job.created_at.desc())).all()


@app.get("/api/jobs/{job_id}")
def get_job(job_id: int, session: Session = Depends(get_session)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    results = session.exec(select(JobResult).where(JobResult.job_id == job_id)).all()
    return {"job": job, "results": results}
