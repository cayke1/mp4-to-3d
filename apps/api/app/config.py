from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Core
    database_url: str = "sqlite+aiosqlite:///./data/poc3d.db"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "dev-secret-key"
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]

    # Storage
    upload_dir: str = "/tmp/poc3d/uploads"
    artifacts_dir: str = "/tmp/poc3d/artifacts"

    # Pipeline feature flags — false = usar stubs locais
    use_real_ffmpeg: bool = False
    use_real_colmap: bool = False
    use_real_nerf: bool = False

    # Celery (default para redis_url se vazio)
    celery_broker_url: str = ""
    celery_result_backend: str = ""

    # Upload
    chunk_size_bytes: int = 5 * 1024 * 1024  # 5 MB

    @property
    def broker_url(self) -> str:
        return self.celery_broker_url or self.redis_url

    @property
    def result_backend(self) -> str:
        return self.celery_result_backend or self.redis_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
