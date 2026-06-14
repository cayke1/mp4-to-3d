from datetime import datetime
from pydantic import BaseModel
from app.models.video import VideoStatus


class VideoUploadInitSchema(BaseModel):
    filename: str
    size_bytes: int
    total_chunks: int


class ChunkAckSchema(BaseModel):
    received_chunk: int
    received_chunks: int
    total_chunks: int
    complete: bool


class VideoSchema(BaseModel):
    model_config = {"from_attributes": True}

    id: str
    filename: str
    original_filename: str
    size_bytes: int
    status: VideoStatus
    upload_date: datetime
    total_chunks: int | None
    received_chunks: int
