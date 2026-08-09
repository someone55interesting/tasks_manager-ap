# ФАЙЛ: app/schemas.py
from pydantic import BaseModel, ConfigDict

class TaskCreate(BaseModel): title: str; description: str; is_done: bool = False
class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    is_done: bool | None = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "is_done": True
            }
        }
    }
    
class TaskResponse(BaseModel):
    id: int; title: str; description: str; is_done: bool; owner_id: int
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel): username: str; password: str
class UserLogin(BaseModel): username: str; password: str
class Token(BaseModel): access_token: str; token_type: str
class AttachmentResponse(BaseModel): id: int; task_id: int; original_name: str; stored_name: str; size: int
