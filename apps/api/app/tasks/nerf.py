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

# Passos de treinamento para simular progresso granular no stub
_STUB_STEPS = [
    (57.0, "[NERF] STUB: Convertendo poses COLMAP"),
    (62.0, "[NERF] STUB: Treinando etapa 1000/10000"),
    (67.0, "[NERF] STUB: Treinando etapa 3000/10000"),
    (72.0, "[NERF] STUB: Treinando etapa 5000/10000"),
    (77.0, "[NERF] STUB: Treinando etapa 7000/10000"),
    (82.0, "[NERF] STUB: Treinando etapa 10000/10000"),
    (84.0, "[NERF] STUB: Refinamento concluído"),
]


@celery_app.task(bind=True, name="tasks.run_nerf", max_retries=1)
def run_nerf(self, ctx: dict) -> dict:
    job_id = ctx["job_id"]
    colmap_workspace = ctx["colmap_workspace"]
    nerf_output = os.path.join(settings.artifacts_dir, job_id, "nerf")
    os.makedirs(nerf_output, exist_ok=True)

    update_job_status(job_id, JobStatus.DENSE_RECONSTRUCTION, 56.0)
    publish_progress(job_id, "dense_reconstruction", 56.0,
                     "[NERF] Iniciando reconstrução densa / treinamento NeRF")

    if not settings.use_real_nerf:
        logger.info("[NERF] Modo stub — copiando output de fixture", job_id=job_id)
        for progress, message in _STUB_STEPS:
            publish_progress(job_id, "dense_reconstruction", progress, message)
        copy_fixture("stub_nerf_output", nerf_output)
        update_job_status(job_id, JobStatus.DENSE_RECONSTRUCTION, 85.0)
        publish_progress(job_id, "dense_reconstruction", 85.0,
                         "[NERF] STUB: Treinamento concluído")
    else:
        _run_nerfstudio(colmap_workspace, nerf_output, job_id)

    logger.info("[NERF] Concluído", job_id=job_id, nerf_output=nerf_output)
    return {**ctx, "nerf_output_dir": nerf_output}


def _run_nerfstudio(colmap_workspace: str, nerf_output: str, job_id: str) -> None:
    """Executa ns-train nerfacto com output em nerf_output."""
    data_dir = os.path.join(colmap_workspace, "sparse", "0")
    cmd = [
        "ns-train", "nerfacto",
        "--data", colmap_workspace,
        "--output-dir", nerf_output,
        "--max-num-iterations", "30000",
        "--pipeline.model.predict-normals", "True",
    ]
    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    step = 0
    for line in proc.stdout:
        line = line.strip()
        if "Step" in line:
            try:
                step = int(line.split("Step")[1].split("/")[0].strip())
                pct = 55.0 + (step / 30000) * 30.0
                publish_progress(job_id, "dense_reconstruction", pct,
                                 f"[NERF] Treinando etapa {step}/30000")
            except (ValueError, IndexError):
                pass
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"[NERF] ns-train falhou com código {proc.returncode}")
    update_job_status(job_id, JobStatus.DENSE_RECONSTRUCTION, 85.0)
    publish_progress(job_id, "dense_reconstruction", 85.0, "[NERF] Treinamento concluído")
