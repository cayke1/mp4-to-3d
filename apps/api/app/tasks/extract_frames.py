import os
import subprocess
import structlog

from app.tasks.celery_app import celery_app
from app.services.progress import publish_progress
from app.services.storage import copy_fixture
from app.config import get_settings
from app.tasks._db import update_job_status
from app.models.job import JobStatus

logger = structlog.get_logger()
settings = get_settings()


@celery_app.task(bind=True, name="tasks.extract_frames", max_retries=2)
def extract_frames(self, ctx: dict) -> dict:
    job_id = ctx["job_id"]
    video_path = ctx["video_path"]
    frames_dir = os.path.join(settings.artifacts_dir, job_id, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    update_job_status(job_id, JobStatus.EXTRACTING_FRAMES, 2.0)
    publish_progress(job_id, "extracting_frames", 2.0,
                     "[FFMPEG] Iniciando extração de frames")

    if not settings.use_real_ffmpeg:
        logger.info("[FFMPEG] Modo stub — copiando frames de fixture", job_id=job_id)
        copy_fixture("frames", frames_dir)
        publish_progress(job_id, "extracting_frames", 14.0,
                         "[FFMPEG] STUB: 3 frames de fixture copiados")
    else:
        cmd = [
            "ffmpeg", "-i", video_path,
            "-vf", "fps=2",
            "-q:v", "2",
            f"{frames_dir}/frame_%04d.jpg",
            "-y",
        ]
        try:
            proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
            logger.info("[FFMPEG] Extração concluída", job_id=job_id, stderr=proc.stderr[-500:])
        except subprocess.CalledProcessError as exc:
            publish_progress(job_id, "extracting_frames", 0,
                             f"[FFMPEG] ERRO: {exc.stderr[-300:]}", error=True)
            update_job_status(job_id, JobStatus.FAILED, 0, error_message=str(exc.stderr))
            raise self.retry(exc=exc, countdown=5)

    frame_count = len([f for f in os.listdir(frames_dir) if f.endswith(".jpg")])
    publish_progress(job_id, "extracting_frames", 15.0,
                     f"[FFMPEG] {frame_count} frames extraídos")
    logger.info("[FFMPEG] Concluído", job_id=job_id, frame_count=frame_count)

    return {**ctx, "frames_dir": frames_dir, "frame_count": frame_count}
