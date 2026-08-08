# ФАЙЛ: app/core/logger.py
import logging
from logging.config import dictConfig
from .config import settings

dictConfig({
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"default": {"format": "%(asctime)s - %(levelname)s - %(name)s - %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "default"}},
    "root": {"level": settings.LOG_LEVEL, "handlers": ["console"]}
})
logger = logging.getLogger("app")


