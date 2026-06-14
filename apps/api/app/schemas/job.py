from datetime import datetime
from pydantic import BaseModel
from app.models.job import JobStatus


class JobCreateSchema(BaseModel):
    video_id: str


class JobSchema(BaseModel):
    model_config = {"from_attributes": True}

    id: str
    video_id: str
    status: JobStatus
    progress: float
    created_at: datetime
    updated_at: datetime
    error_message: str | None = None
    celery_task_id: str | None = None
