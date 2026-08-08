# ФАЙЛ: app/application/use_cases/tasks.py
import json
from dataclasses import dataclass
from app.domain.entities import TaskEntity, AttachmentEntity
from app.domain.exceptions import TaskNotFoundError
from app.application.interfaces import TaskRepository, CacheService, StorageService

@dataclass
class CreateTaskDTO:
    title: str; description: str; is_done: bool; owner_id: int

@dataclass
class UpdateTaskDTO:
    task_id: int; user_id: int
    title: str | None = None; description: str | None = None; is_done: bool | None = None

class TaskUseCases:
    def __init__(self, task_repo: TaskRepository, cache: CacheService, storage: StorageService):
        self.task_repo = task_repo; self.cache = cache; self.storage = storage

    async def create_task(self, dto: CreateTaskDTO) -> TaskEntity:
        task = TaskEntity(id=None, title=dto.title, description=dto.description, is_done=dto.is_done, owner_id=dto.owner_id)
        saved = await self.task_repo.create(task)
        await self.cache.invalidate_user_tasks(dto.owner_id)
        return saved

    async def get_tasks(self, user_id: int, skip: int, limit: int, is_done: bool | None, q: str | None) -> list[dict]:
        cache_key = f"user:{user_id}:tasks:{skip}:{limit}:{is_done}:{q}"
        cached = await self.cache.get_tasks(cache_key)
        if cached: return json.loads(cached)
        
        tasks = await self.task_repo.get_by_owner(user_id, skip, limit, is_done, q)
        tasks_data = [{"id": t.id, "title": t.title, "description": t.description, "is_done": t.is_done, "owner_id": t.owner_id} for t in tasks]
        await self.cache.set_tasks(cache_key, json.dumps(tasks_data), ttl=300)
        return tasks_data

    async def get_task(self, task_id: int, user_id: int) -> TaskEntity:
        task = await self.task_repo.get_by_id(task_id)
        if not task: raise TaskNotFoundError("Task not found")
        task.check_ownership(user_id)
        return task

    async def update_task(self, dto: UpdateTaskDTO) -> TaskEntity:
        task = await self.get_task(dto.task_id, dto.user_id)
        if dto.title is not None: task.title = dto.title
        if dto.description is not None: task.description = dto.description
        if dto.is_done is not None: task.is_done = dto.is_done
        
        updated = await self.task_repo.update(task)
        await self.cache.invalidate_user_tasks(dto.user_id)
        return updated

    async def delete_task(self, task_id: int, user_id: int) -> None:
        task = await self.get_task(task_id, user_id)
        await self.task_repo.delete(task.id)
        await self.cache.invalidate_user_tasks(user_id)

    async def upload_attachment(self, task_id: int, user_id: int, filename: str, file_generator) -> AttachmentEntity:
        task = await self.get_task(task_id, user_id)
        stored_name, size = await self.storage.save_file(filename, file_generator)
        attachment = AttachmentEntity(id=None, task_id=task.id, original_name=filename, stored_name=stored_name, size=size)
        return await self.task_repo.add_attachment(attachment)
