import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class GeneratedModel(Base):
    __tablename__ = "generated_models"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    job_id: Mapped[str] = mapped_column(
        ForeignKey("reconstruction_jobs.id"), nullable=False, unique=True
    )
    glb_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    preview_image_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    # JSON string: {"vertices": 12500, "faces": 24800, "nerf_steps": 10000}
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    job: Mapped["ReconstructionJob"] = relationship(  # noqa: F821
        back_populates="generated_model"
    )
