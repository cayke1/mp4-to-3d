"""
Testes de integração para as tasks Celery em modo stub.
Executamos as tasks de forma síncrona com .apply() (sem broker).
"""
import os
import pytest

from app.config import get_settings

settings = get_settings()


def _make_ctx(job_id: str) -> dict:
    # Cria diretório de uploads com arquivo vídeo fake
    upload_dir = settings.upload_dir
    os.makedirs(upload_dir, exist_ok=True)
    video_path = os.path.join(upload_dir, f"{job_id}_fake.mp4")
    with open(video_path, "wb") as f:
        f.write(b"fake-video")
    return {"job_id": job_id, "video_path": video_path}


@pytest.mark.asyncio
async def test_extract_frames_stub(tmp_path, monkeypatch):
    """extract_frames em modo stub cria frames_dir com arquivos .jpg."""
    monkeypatch.setattr("app.tasks._db.update_job_status", lambda *a, **kw: None)
    monkeypatch.setattr("app.services.progress.publish_progress", lambda *a, **kw: None)

    from app.tasks.extract_frames import extract_frames

    job_id = "test-ef-001"
    ctx = _make_ctx(job_id)

    result = extract_frames.apply(args=[ctx]).get()

    assert "frames_dir" in result
    assert os.path.isdir(result["frames_dir"])
    frames = [f for f in os.listdir(result["frames_dir"]) if f.endswith(".jpg")]
    assert len(frames) >= 1


@pytest.mark.asyncio
async def test_colmap_stub(tmp_path, monkeypatch):
    """run_colmap em modo stub cria workspace com estrutura COLMAP."""
    monkeypatch.setattr("app.tasks._db.update_job_status", lambda *a, **kw: None)
    monkeypatch.setattr("app.services.progress.publish_progress", lambda *a, **kw: None)

    from app.tasks.extract_frames import extract_frames
    from app.tasks.colmap import run_colmap

    job_id = "test-colmap-001"
    ctx = _make_ctx(job_id)
    ctx = extract_frames.apply(args=[ctx]).get()
    result = run_colmap.apply(args=[ctx]).get()

    assert "colmap_workspace" in result
    assert os.path.isdir(result["colmap_workspace"])


@pytest.mark.asyncio
async def test_full_pipeline_stub(tmp_path, monkeypatch):
    """Pipeline completo em stub deve terminar com glb_path válido."""
    monkeypatch.setattr("app.tasks._db.update_job_status", lambda *a, **kw: None)
    monkeypatch.setattr("app.tasks._db.save_generated_model", lambda *a, **kw: None)
    monkeypatch.setattr("app.services.progress.publish_progress", lambda *a, **kw: None)

    from app.tasks.extract_frames import extract_frames
    from app.tasks.colmap import run_colmap
    from app.tasks.nerf import run_nerf
    from app.tasks.export_glb import export_glb

    job_id = "test-full-001"
    ctx = _make_ctx(job_id)
    ctx = extract_frames.apply(args=[ctx]).get()
    ctx = run_colmap.apply(args=[ctx]).get()
    ctx = run_nerf.apply(args=[ctx]).get()
    result = export_glb.apply(args=[ctx]).get()

    assert "glb_path" in result
    glb_abs = os.path.join(settings.artifacts_dir, result["glb_path"])
    assert os.path.exists(glb_abs), f"GLB não encontrado em {glb_abs}"
    assert os.path.getsize(glb_abs) > 0
