import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db
from app.logging_config import setup_logging
from app.routers import videos, jobs, websocket

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.artifacts_dir, exist_ok=True)
    await init_db()
    yield


app = FastAPI(
    title="POC 3D Reconstruction API",
    version="0.1.0",
    description="Pipeline de reconstrução 3D a partir de vídeo",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GLB e artefatos servidos diretamente
os.makedirs(settings.artifacts_dir, exist_ok=True)
app.mount("/artifacts", StaticFiles(directory=settings.artifacts_dir), name="artifacts")

app.include_router(videos.router, prefix="/videos", tags=["videos"])
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(websocket.router, tags=["websocket"])


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "version": "0.1.0"}
