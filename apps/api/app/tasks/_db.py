"""
Utilitários síncronos de banco de dados para uso dentro de tasks Celery.
Workers Celery rodam em threads síncronas — usamos SQLAlchemy síncrono aqui.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.job import ReconstructionJob, JobStatus
from app.models.generated_model import GeneratedModel

# Engine síncrona para o worker (SQLite síncrono)
_sync_db_url = get_settings().database_url.replace(
    "sqlite+aiosqlite", "sqlite"
)
_engine = create_engine(_sync_db_url, connect_args={"check_same_thread": False})


def _get_session() -> Session:
    return Session(_engine)


def update_job_status(
    job_id: str,
    status: JobStatus,
    progress: float,
    error_message: str | None = None,
) -> None:
    with _get_session() as session:
        job = session.get(ReconstructionJob, job_id)
        if job:
            job.status = status
            job.progress = progress
            job.updated_at = datetime.now(timezone.utc)
            if error_message:
                job.error_message = error_message
            session.commit()


def save_generated_model(
    job_id: str,
    glb_path: str,
    metadata_json: str | None = None,
) -> None:
    with _get_session() as session:
        model = GeneratedModel(
            id=str(uuid.uuid4()),
            job_id=job_id,
            glb_path=glb_path,
            metadata_json=metadata_json,
        )
        session.add(model)
        session.commit()
