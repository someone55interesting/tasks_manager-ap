# ФАЙЛ: app/domain/entities.py
from dataclasses import dataclass, field
from .exceptions import AccessDeniedError

@dataclass(slots=True)
class UserEntity:
    id: int | None
    username: str
    hashed_password: str

@dataclass(slots=True)
class AttachmentEntity:
    id: int | None
    task_id: int
    original_name: str
    stored_name: str
    size: int

@dataclass(slots=True)
class TaskEntity:
    id: int | None
    title: str
    description: str
    is_done: bool
    owner_id: int
    attachments: list[AttachmentEntity] = field(default_factory=list)

    def check_ownership(self, user_id: int) -> None:
        if self.owner_id != user_id:
            raise AccessDeniedError("Access denied")
