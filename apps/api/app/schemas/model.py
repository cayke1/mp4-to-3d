from datetime import datetime
from pydantic import BaseModel


class GeneratedModelSchema(BaseModel):
    id: str
    job_id: str
    glb_url: str
    preview_image_url: str | None = None
    created_at: datetime
    metadata_json: str | None = None
