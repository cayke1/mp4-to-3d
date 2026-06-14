"""
Orquestra o pipeline de reconstrução como uma chain Celery.
Cada task recebe o ctx dict do step anterior e retorna ctx enriquecido.
"""
from celery import chain

from app.tasks.extract_frames import extract_frames
from app.tasks.colmap import run_colmap
from app.tasks.nerf import run_nerf
from app.tasks.export_glb import export_glb


def dispatch_pipeline(job_id: str, video_path: str) -> str:
    """
    Monta e despacha a chain. Retorna o ID da task raiz (armazenado no DB).
    ctx flui entre as tasks: {job_id, video_path} → +frames_dir → +colmap_workspace → +nerf_output_dir → +glb_path
    """
    initial_ctx = {"job_id": job_id, "video_path": video_path}

    task_chain = chain(
        extract_frames.s(initial_ctx),
        run_colmap.s(),
        run_nerf.s(),
        export_glb.s(),
    )
    result = task_chain.apply_async()
    return result.id
