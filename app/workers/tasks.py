from app.core.celery import celery_app
import time

@celery_app.task
def long_task():
    print("Task started...")
    time.sleep(10)
    print("task finished...")
    return "Done"