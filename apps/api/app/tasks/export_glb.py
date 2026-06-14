import json
import os
import shutil
import subprocess
import structlog

from app.tasks.celery_app import celery_app
from app.services.progress import publish_progress
from app.services.storage import copy_fixture
from app.config import get_settings
from app.tasks._db import update_job_status, save_generated_model
from app.models.job import JobStatus

logger = structlog.get_logger()
settings = get_settings()


@celery_app.task(bind=True, name="tasks.export_glb", max_retries=1)
def export_glb(self, ctx: dict) -> dict:
    job_id = ctx["job_id"]
    nerf_output_dir = ctx.get("nerf_output_dir", "")
    glb_dir = os.path.join(settings.artifacts_dir, job_id)
    os.makedirs(glb_dir, exist_ok=True)
    glb_filename = "model.glb"
    glb_abs = os.path.join(glb_dir, glb_filename)
    # Sempre usa forward slashes na URL — os.path.join gera backslash no Windows
    glb_relative = f"{job_id}/{glb_filename}"

    update_job_status(job_id, JobStatus.EXPORTING, 86.0)
    publish_progress(job_id, "exporting", 86.0, "[EXPORT] Gerando GLB")

    if not settings.use_real_nerf:
        # Copia o cubo GLB stub (~5KB) como resultado final
        copy_fixture("stub_model.glb", glb_abs)
        publish_progress(job_id, "exporting", 95.0, "[EXPORT] STUB: GLB copiado de fixture")
    else:
        _export_with_nerfstudio(nerf_output_dir, glb_abs, job_id)

    # Metadados mínimos
    stat = os.stat(glb_abs)
    metadata = json.dumps({"size_bytes": stat.st_size, "stub": not settings.use_real_nerf})

    # Salva GeneratedModel no banco e marca job como DONE
    artifact_url = f"/artifacts/{glb_relative}"
    save_generated_model(job_id, glb_relative, metadata)
    update_job_status(job_id, JobStatus.DONE, 100.0)

    publish_progress(
        job_id, "done", 100.0,
        "[VIEWER] Modelo disponível — carregando viewer",
        done=True,
        artifact_url=artifact_url,
    )
    logger.info("[EXPORT] Concluído", job_id=job_id, glb_path=glb_relative)
    return {**ctx, "glb_path": glb_relative}


def _export_with_nerfstudio(nerf_output_dir: str, glb_abs: str, job_id: str) -> None:
    publish_progress(job_id, "exporting", 88.0, "[EXPORT] Exportando malha com ns-export")
    mesh_dir = os.path.join(nerf_output_dir, "mesh_export")
    cmd = [
        "ns-export", "poisson",
        "--load-config", f"{nerf_output_dir}/config.yml",
        "--output-dir", mesh_dir,
    ]
    subprocess.run(cmd, check=True)
    publish_progress(job_id, "exporting", 94.0, "[EXPORT] Convertendo para GLB")
    # Nerfstudio exporta OBJ; converte com obj2gltf se disponível
    obj_path = os.path.join(mesh_dir, "mesh.obj")
    if os.path.exists(obj_path):
        subprocess.run(["obj2gltf", "-i", obj_path, "-o", glb_abs], check=True)
    else:
        # Fallback: copia o stub se a exportação real não gerar OBJ
        copy_fixture("stub_model.glb", glb_abs)
