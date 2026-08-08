# ФАЙЛ: app/infrastructure/db/repositories.py
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.domain.entities import UserEntity, TaskEntity, AttachmentEntity
from app.application.interfaces import UserRepository, TaskRepository
from .models import User, Task, Attachment

class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession): self.session = session

    async def get_by_username(self, username: str) -> UserEntity | None:
        res = await self.session.execute(select(User).where(User.username == username))
        user = res.scalar_one_or_none()
        return UserEntity(id=user.id, username=user.username, hashed_password=user.hashed_password) if user else None

    async def get_by_id(self, user_id: int) -> UserEntity | None:
        res = await self.session.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        return UserEntity(id=user.id, username=user.username, hashed_password=user.hashed_password) if user else None

    async def create(self, user: UserEntity) -> UserEntity:
        db_user = User(username=user.username, hashed_password=user.hashed_password)
        self.session.add(db_user)
        await self.session.commit()
        await self.session.refresh(db_user)
        user.id = db_user.id
        return user

class SQLAlchemyTaskRepository(TaskRepository):
    def __init__(self, session: AsyncSession): self.session = session

    async def create(self, task: TaskEntity) -> TaskEntity:
        db_task = Task(title=task.title, description=task.description, is_done=task.is_done, owner_id=task.owner_id)
        self.session.add(db_task)
        await self.session.commit()
        await self.session.refresh(db_task)
        task.id = db_task.id
        return task

    async def get_by_id(self, task_id: int) -> TaskEntity | None:
        res = await self.session.execute(select(Task).options(selectinload(Task.attachments)).where(Task.id == task_id))
        t = res.scalar_one_or_none()
        if not t: return None
        atts = [AttachmentEntity(id=a.id, task_id=a.task_id, original_name=a.original_name, stored_name=a.stored_name, size=a.size) for a in t.attachments]
        return TaskEntity(id=t.id, title=t.title, description=t.description, is_done=t.is_done, owner_id=t.owner_id, attachments=atts)

    async def get_by_owner(self, owner_id: int, skip: int, limit: int, is_done: bool | None, q: str | None) -> list[TaskEntity]:
        query = select(Task).where(Task.owner_id == owner_id)
        if is_done is not None: query = query.where(Task.is_done == is_done)
        if q: query = query.where(Task.title.ilike(f"%{q}%"))
        query = query.order_by(desc(Task.id)).offset(skip).limit(limit) if limit else query.order_by(desc(Task.id)).offset(skip)
        res = await self.session.execute(query)
        db_tasks = res.scalars().all()
        return [TaskEntity(id=t.id, title=t.title, description=t.description, is_done=t.is_done, owner_id=t.owner_id) for t in db_tasks]

    async def update(self, task: TaskEntity) -> TaskEntity:
        res = await self.session.execute(select(Task).where(Task.id == task.id))
        db_task = res.scalar_one()
        db_task.title = task.title
        db_task.description = task.description
        db_task.is_done = task.is_done
        await self.session.commit()
        return task

    async def delete(self, task_id: int) -> None:
        res = await self.session.execute(select(Task).where(Task.id == task_id))
        db_task = res.scalar_one()
        await self.session.delete(db_task)
        await self.session.commit()

    async def add_attachment(self, attachment: AttachmentEntity) -> AttachmentEntity:
        db_att = Attachment(task_id=attachment.task_id, stored_name=attachment.stored_name, original_name=attachment.original_name, size=attachment.size)
        self.session.add(db_att)
        await self.session.commit()
        await self.session.refresh(db_att)
        attachment.id = db_att.id
        return attachment
