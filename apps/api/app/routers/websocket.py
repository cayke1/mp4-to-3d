import json
import asyncio
import structlog
import redis.asyncio as aioredis
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.config import get_settings

router = APIRouter()
logger = structlog.get_logger()
settings = get_settings()


@router.websocket("/jobs/{job_id}/progress")
async def job_progress_ws(job_id: str, websocket: WebSocket) -> None:
    """
    Faz subscribe no canal Redis do job e encaminha cada mensagem para o cliente WebSocket.
    O cliente recebe ProgressEvent em JSON até done=true ou error=true.
    """
    await websocket.accept()
    logger.info("[VIEWER] WebSocket conectado", job_id=job_id)

    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
    pubsub = redis_client.pubsub()
    channel = f"job:{job_id}:progress"
    await pubsub.subscribe(channel)

    try:
        async for raw_message in pubsub.listen():
            if raw_message["type"] != "message":
                continue
            data = raw_message["data"]
            await websocket.send_text(data)

            try:
                parsed = json.loads(data)
                if parsed.get("done") or parsed.get("error"):
                    break
            except json.JSONDecodeError:
                pass

    except WebSocketDisconnect:
        logger.info("[VIEWER] WebSocket desconectado", job_id=job_id)
    except asyncio.CancelledError:
        pass
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()
        await redis_client.aclose()
