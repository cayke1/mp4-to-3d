import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum as SAEnum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class VideoStatus(str, enum.Enum):
    UPLOADING = "uploading"
    READY = "ready"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(512), nullable=False)
    path: Mapped[str] = mapped_column(String(1024), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[VideoStatus] = mapped_column(
        SAEnum(VideoStatus), default=VideoStatus.UPLOADING, nullable=False
    )
    upload_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    total_chunks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    received_chunks: Mapped[int] = mapped_column(Integer, default=0)

    jobs: Mapped[list["ReconstructionJob"]] = relationship(  # noqa: F821
        back_populates="video", lazy="select"
    )
