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


@celery_app.task(bind=True, name="tasks.run_colmap", max_retries=1)
def run_colmap(self, ctx: dict) -> dict:
    job_id = ctx["job_id"]
    frames_dir = ctx["frames_dir"]
    workspace = os.path.join(settings.artifacts_dir, job_id, "colmap")
    sparse_dir = os.path.join(workspace, "sparse", "0")
    os.makedirs(sparse_dir, exist_ok=True)

    update_job_status(job_id, JobStatus.EXTRACTING_FEATURES, 16.0)
    publish_progress(job_id, "extracting_features", 16.0,
                     "[COLMAP] Iniciando extração de features")

    if not settings.use_real_colmap:
        logger.info("[COLMAP] Modo stub — copiando workspace de fixture", job_id=job_id)
        copy_fixture("colmap_sparse", workspace)

        publish_progress(job_id, "extracting_features", 25.0,
                         "[COLMAP] STUB: 1024 features detectadas")
        publish_progress(job_id, "sparse_reconstruction", 40.0,
                         "[COLMAP] STUB: Matching concluído")
        update_job_status(job_id, JobStatus.SPARSE_RECONSTRUCTION, 55.0)
        publish_progress(job_id, "sparse_reconstruction", 55.0,
                         "[COLMAP] STUB: Reconstrução esparsa concluída")
    else:
        db_path = os.path.join(workspace, "database.db")
        _run_colmap_feature_extractor(frames_dir, db_path, job_id)
        _run_colmap_matcher(db_path, job_id)
        _run_colmap_mapper(frames_dir, db_path, sparse_dir, job_id)

    logger.info("[COLMAP] Concluído", job_id=job_id, workspace=workspace)
    return {**ctx, "colmap_workspace": workspace}


def _run_colmap_feature_extractor(frames_dir: str, db_path: str, job_id: str) -> None:
    update_job_status(job_id, JobStatus.EXTRACTING_FEATURES, 20.0)
    cmd = [
        "colmap", "feature_extractor",
        "--database_path", db_path,
        "--image_path", frames_dir,
        "--ImageReader.single_camera", "1",
    ]
    subprocess.run(cmd, check=True)
    publish_progress(job_id, "extracting_features", 30.0,
                     "[COLMAP] Features extraídas")


def _run_colmap_matcher(db_path: str, job_id: str) -> None:
    update_job_status(job_id, JobStatus.EXTRACTING_FEATURES, 32.0)
    cmd = ["colmap", "exhaustive_matcher", "--database_path", db_path]
    subprocess.run(cmd, check=True)
    publish_progress(job_id, "sparse_reconstruction", 40.0,
                     "[COLMAP] Matching concluído")


def _run_colmap_mapper(
    frames_dir: str, db_path: str, sparse_dir: str, job_id: str
) -> None:
    update_job_status(job_id, JobStatus.SPARSE_RECONSTRUCTION, 42.0)
    os.makedirs(sparse_dir, exist_ok=True)
    cmd = [
        "colmap", "mapper",
        "--database_path", db_path,
        "--image_path", frames_dir,
        "--output_path", os.path.dirname(sparse_dir),
    ]
    subprocess.run(cmd, check=True)
    update_job_status(job_id, JobStatus.SPARSE_RECONSTRUCTION, 55.0)
    publish_progress(job_id, "sparse_reconstruction", 55.0,
                     "[COLMAP] Reconstrução esparsa concluída")
