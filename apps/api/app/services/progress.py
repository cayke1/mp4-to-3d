"""
Publica eventos de progresso no canal Redis do job.
O WebSocket router faz subscribe e encaminha ao browser.
"""
import json
from datetime import datetime, timezone

import redis

from app.config import get_settings

_redis_client: redis.Redis | None = None


def _get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(get_settings().redis_url, decode_responses=True)
    return _redis_client


def publish_progress(
    job_id: str,
    step: str,
    progress: float,
    message: str,
    error: bool = False,
    done: bool = False,
    artifact_url: str | None = None,
) -> None:
    payload = {
        "job_id": job_id,
        "step": step,
        "progress": round(progress, 1),
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "error": error,
        "done": done,
        "artifact_url": artifact_url,
    }
    channel = f"job:{job_id}:progress"
    _get_redis().publish(channel, json.dumps(payload))
