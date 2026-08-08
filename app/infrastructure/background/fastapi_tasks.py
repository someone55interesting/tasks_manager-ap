# ФАЙЛ: app/infrastructure/background/fastapi_tasks.py
from app.core.config import settings
from app.core.logger import logger
import os

def save_tasks_log(task_id: int, user_id: int):
    try:
        os.makedirs(os.path.dirname(settings.LOG_FILE_PATH), exist_ok=True)
        with open(settings.LOG_FILE_PATH, "a") as file:
            file.write(f"Task {task_id} created by user {user_id}\n")
    except Exception:
        logger.exception("Error writing task log")