# ФАЙЛ: app/presentation/api/tasks.py
from fastapi import APIRouter, Query, UploadFile, File, BackgroundTasks
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, AttachmentResponse
from app.presentation.dependencies import CurrentUser, TaskUCDep
from app.application.use_cases.tasks import CreateTaskDTO, UpdateTaskDTO
from app.infrastructure.background.celery_app import long_task
from app.infrastructure.background.fastapi_tasks import save_tasks_log

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/test-celery")
async def task_celery():
    long_task.delay()
    return {"message": "Task Send to Celery"}

@router.post("/", response_model=TaskResponse)
async def create_task(task: TaskCreate, bg_tasks: BackgroundTasks, current_user: CurrentUser, uc: TaskUCDep):
    new_task = await uc.create_task(CreateTaskDTO(title=task.title, description=task.description, is_done=task.is_done, owner_id=current_user.id))
    bg_tasks.add_task(save_tasks_log, new_task.id, current_user.id)
    return new_task

@router.get("/", response_model=list[TaskResponse])
async def get_tasks(
    current_user: CurrentUser, uc: TaskUCDep,
    skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), is_done: bool | None = None, q: str | None = None
):
    return await uc.get_tasks(current_user.id, skip, limit, is_done, q)

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, current_user: CurrentUser, uc: TaskUCDep):
    # try..except больше нет, работает глобальный обработчик!
    return await uc.get_task(task_id, current_user.id)

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task: TaskUpdate, current_user: CurrentUser, uc: TaskUCDep):
    return await uc.update_task(UpdateTaskDTO(task_id=task_id, user_id=current_user.id, title=task.title, description=task.description, is_done=task.is_done))

@router.delete("/{task_id}")
async def delete_task(task_id: int, current_user: CurrentUser, uc: TaskUCDep):
    await uc.delete_task(task_id, current_user.id)
    return {"message": "Task deleted"}

@router.post("/{task_id}/upload", response_model=AttachmentResponse)
async def upload_file(task_id: int, current_user: CurrentUser, uc: TaskUCDep, file: UploadFile = File(...)):
    return await uc.upload_attachment(task_id, current_user.id, file.filename, file)
