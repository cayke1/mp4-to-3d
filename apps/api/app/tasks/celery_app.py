import sys
from celery import Celery
from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "poc3d",
    broker=settings.broker_url,
    backend=settings.result_backend,
    include=[
        "app.tasks.extract_frames",
        "app.tasks.colmap",
        "app.tasks.nerf",
        "app.tasks.export_glb",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    # Re-enfileira se o worker crashar no meio da task
    task_acks_late=True,
    # Um job por worker (crítico para não sobrecarregar GPU)
    worker_prefetch_multiplier=1,
    result_expires=3600 * 24,
    task_routes={
        "app.tasks.*": {"queue": "reconstruction"},
    },
    # Windows não tem fork — solo pool evita o erro "not enough values to unpack"
    # do billiard. Em Linux/Docker o prefork padrão é usado.
    worker_pool="solo" if sys.platform == "win32" else "prefork",
)
