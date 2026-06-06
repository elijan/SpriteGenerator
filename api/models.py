from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Asset(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    local_path: str
    s3_url: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    asset_id: int = Field(foreign_key="asset.id")
    style_prompt: Optional[str] = None
    directions: str  # JSON-encoded list e.g. '["E","W"]'
    status: str = "pending"  # pending | running | completed | failed
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


class JobResult(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: int = Field(foreign_key="job.id")
    direction: str
    view_url: Optional[str] = None
    sprite_url: Optional[str] = None
