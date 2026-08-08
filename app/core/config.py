# ФАЙЛ: app/core/config.py
import os
from pydantic import ConfigDict
from pydantic_settings import BaseSettings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=os.path.join(BASE_DIR, ".env"), extra="allow")
    DATABASE_URL: str
    SYNC_DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    LOG_LEVEL: str = "INFO"
    REDIS_URL: str
    LOG_FILE_PATH: str = os.path.join(BASE_DIR, "logs", "tasks_logger.txt")

settings = Settings()

