import os
import uuid
import shutil
import structlog
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.dependencies import get_db
from app.models.video import Video, VideoStatus
from app.models.job import ReconstructionJob
from app.schemas.video import VideoSchema, VideoUploadInitSchema, ChunkAckSchema
from app.schemas.job import JobSchema

router = APIRouter()
logger = structlog.get_logger()
settings = get_settings()


@router.post("/upload", response_model=VideoSchema)
async def initiate_upload(
    body: VideoUploadInitSchema,
    db: AsyncSession = Depends(get_db),
) -> VideoSchema:
    """Inicia o upload, cria registro no banco e retorna o video_id."""
    safe_name = f"{uuid.uuid4()}_{body.filename.replace(' ', '_')}"
    video_path = os.path.join(settings.upload_dir, safe_name)
    os.makedirs(settings.upload_dir, exist_ok=True)

    video = Video(
        filename=safe_name,
        original_filename=body.filename,
        path=video_path,
        size_bytes=body.size_bytes,
        status=VideoStatus.UPLOADING,
        total_chunks=body.total_chunks,
        received_chunks=0,
    )
    db.add(video)
    await db.commit()
    await db.refresh(video)

    logger.info("[UPLOAD] Iniciado", video_id=video.id, filename=body.filename,
                size_bytes=body.size_bytes, total_chunks=body.total_chunks)
    return VideoSchema.model_validate(video)


@router.post("/{video_id}/chunk", response_model=ChunkAckSchema)
async def upload_chunk(
    video_id: str,
    chunk_index: int = Form(...),
    chunk: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> ChunkAckSchema:
    """Recebe um chunk e escreve na posição correta do arquivo."""
    result = await db.execute(select(Video).where(Video.id == video_id))
    video = result.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video não encontrado")
    if video.status != VideoStatus.UPLOADING:
        raise HTTPException(status_code=400, detail="Upload já finalizado")

    chunk_dir = os.path.join(settings.upload_dir, f"{video_id}_chunks")
    os.makedirs(chunk_dir, exist_ok=True)
    chunk_path = os.path.join(chunk_dir, f"chunk_{chunk_index:05d}")

    content = await chunk.read()
    with open(chunk_path, "wb") as f:
        f.write(content)

    video.received_chunks = chunk_index + 1
    await db.commit()

    logger.info("[UPLOAD] Chunk recebido", video_id=video_id,
                chunk_index=chunk_index, size=len(content))

    complete = video.received_chunks >= (video.total_chunks or 1)
    return ChunkAckSchema(
        received_chunk=chunk_index,
        received_chunks=video.received_chunks,
        total_chunks=video.total_chunks or 1,
        complete=complete,
    )


@router.post("/{video_id}/finalize", response_model=JobSchema)
async def finalize_upload(
    video_id: str,
    db: AsyncSession = Depends(get_db),
) -> JobSchema:
    """Une todos os chunks, marca o vídeo como pronto e cria o ReconstructionJob."""
    result = await db.execute(select(Video).where(Video.id == video_id))
    video = result.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video não encontrado")

    chunk_dir = os.path.join(settings.upload_dir, f"{video_id}_chunks")
    final_path = video.path

    # Concatena chunks em ordem
    os.makedirs(os.path.dirname(final_path), exist_ok=True)
    with open(final_path, "wb") as out:
        chunk_files = sorted(os.listdir(chunk_dir))
        for chunk_file in chunk_files:
            with open(os.path.join(chunk_dir, chunk_file), "rb") as f:
                shutil.copyfileobj(f, out)
    shutil.rmtree(chunk_dir, ignore_errors=True)

    video.status = VideoStatus.READY
    await db.commit()

    job = ReconstructionJob(video_id=video_id)
    db.add(job)
    await db.commit()
    await db.refresh(job)

    logger.info("[UPLOAD] Finalizado, job criado", video_id=video_id, job_id=job.id)
    return JobSchema.model_validate(job)


@router.get("/{video_id}", response_model=VideoSchema)
async def get_video(
    video_id: str,
    db: AsyncSession = Depends(get_db),
) -> VideoSchema:
    result = await db.execute(select(Video).where(Video.id == video_id))
    video = result.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video não encontrado")
    return VideoSchema.model_validate(video)
