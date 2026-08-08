# ФАЙЛ: app/infrastructure/background/celery_app.py
from celery import Celery
from app.core.config import settings
import time
import os
from app.core.logger import logger

celery_app = Celery("task_manager", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
celery_app.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"], timezone="UTC", enable_utc=True)

@celery_app.task
def long_task():
    print("Task started...")
    time.sleep(10)
    print("task finished...")
    return "Done"
