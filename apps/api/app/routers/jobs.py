import structlog
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.dependencies import get_db
from app.models.job import ReconstructionJob, JobStatus
from app.models.generated_model import GeneratedModel
from app.schemas.job import JobSchema
from app.schemas.model import GeneratedModelSchema

router = APIRouter()
logger = structlog.get_logger()
settings = get_settings()


@router.post("/{job_id}/start", response_model=JobSchema)
async def start_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> JobSchema:
    """Dispara o pipeline Celery para o job."""
    result = await db.execute(select(ReconstructionJob).where(ReconstructionJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    if job.status not in (JobStatus.PENDING, JobStatus.FAILED):
        raise HTTPException(status_code=400, detail=f"Job em status inválido: {job.status}")

    # Importação lazy para evitar importar Celery no processo principal da API
    from app.tasks.pipeline import dispatch_pipeline
    from app.models.video import Video

    video_result = await db.execute(select(Video).where(Video.id == job.video_id))
    video = video_result.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Vídeo do job não encontrado")

    celery_task_id = dispatch_pipeline(job_id=job.id, video_path=video.path)
    job.celery_task_id = celery_task_id
    job.status = JobStatus.PENDING
    await db.commit()
    await db.refresh(job)

    logger.info("[JOB] Pipeline iniciado", job_id=job.id, celery_task_id=celery_task_id)
    return JobSchema.model_validate(job)


@router.get("/{job_id}", response_model=JobSchema)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> JobSchema:
    result = await db.execute(select(ReconstructionJob).where(ReconstructionJob.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    return JobSchema.model_validate(job)


@router.get("/{job_id}/result", response_model=GeneratedModelSchema)
async def get_result(
    job_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> GeneratedModelSchema:
    result = await db.execute(
        select(GeneratedModel).where(GeneratedModel.job_id == job_id)
    )
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(status_code=404, detail="Modelo ainda não disponível")

    base_url = str(request.base_url).rstrip("/")
    return GeneratedModelSchema(
        id=model.id,
        job_id=model.job_id,
        glb_url=f"{base_url}/artifacts/{model.glb_path}",
        preview_image_url=(
            f"{base_url}/artifacts/{model.preview_image_path}"
            if model.preview_image_path else None
        ),
        created_at=model.created_at,
        metadata_json=model.metadata_json,
    )
