"""Abstração de I/O de arquivos para facilitar futura migração para S3/R2."""
import os
import shutil
from pathlib import Path

from app.config import get_settings

settings = get_settings()


def artifacts_path(job_id: str, *parts: str) -> str:
    path = os.path.join(settings.artifacts_dir, job_id, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def copy_fixture(fixture_name: str, dest_path: str) -> None:
    """Copia um fixture de stub para o destino esperado pelo próximo step."""
    fixture_root = Path(__file__).parent.parent.parent / "tests" / "fixtures"
    src = fixture_root / fixture_name
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest)
    else:
        shutil.copy2(src, dest)
