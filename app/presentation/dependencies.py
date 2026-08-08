# ФАЙЛ: app/presentation/dependencies.py
from typing import Annotated
from fastapi import Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from app.infrastructure.db.database import get_db
from app.infrastructure.db.repositories import SQLAlchemyUserRepository, SQLAlchemyTaskRepository
from app.infrastructure.cache.redis_service import RedisCacheService
from app.infrastructure.storage.local_storage import LocalStorageService
from app.infrastructure.security.jwt_auth import PasslibPasswordService, JoseTokenService
from app.application.use_cases.tasks import TaskUseCases
from app.domain.entities import UserEntity

# Обратите внимание, что URL токена теперь учитывает версию API (v1)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_user_repo(db: AsyncSession = Depends(get_db)): return SQLAlchemyUserRepository(db)
def get_task_repo(db: AsyncSession = Depends(get_db)): return SQLAlchemyTaskRepository(db)
def get_cache_service(): return RedisCacheService()
def get_storage_service(): return LocalStorageService()
def get_pwd_service(): return PasslibPasswordService()
def get_token_service(): return JoseTokenService()

def get_task_uc(repo=Depends(get_task_repo), cache=Depends(get_cache_service), storage=Depends(get_storage_service)):
    return TaskUseCases(repo, cache, storage)

# --- ANNOTATED ТИПЫ (Python 3.11+) ---
UserRepoDep = Annotated[SQLAlchemyUserRepository, Depends(get_user_repo)]
TaskRepoDep = Annotated[SQLAlchemyTaskRepository, Depends(get_task_repo)]
PwdServiceDep = Annotated[PasslibPasswordService, Depends(get_pwd_service)]
TokenServiceDep = Annotated[JoseTokenService, Depends(get_token_service)]
TaskUCDep = Annotated[TaskUseCases, Depends(get_task_uc)]

# ИСПРАВЛЕНО: Аргумент с дефолтным значением (token) перенесен в самый конец
async def get_current_user(
    user_repo: UserRepoDep, 
    token_service: TokenServiceDep,
    token: str = Depends(oauth2_scheme)
) -> UserEntity:
    credentials_exception = HTTPException(status_code=401, detail="Could not validate credentials")
    try:
        payload = token_service.decode_token(token)
        user_id = payload.get("sub")
        if user_id is None: raise credentials_exception
    except JWTError: raise credentials_exception
    
    user = await user_repo.get_by_id(int(user_id))
    if user is None: raise credentials_exception
    return user

CurrentUser = Annotated[UserEntity, Depends(get_current_user)]

# Зависимость для безопасного WebSocket-соединения
# ИСПРАВЛЕНО: Аргумент с дефолтным значением (token) перенесен в самый конец
async def get_ws_current_user(
    user_repo: UserRepoDep, 
    token_service: TokenServiceDep,
    token: str = Query(...)
) -> UserEntity | None:
    try:
        payload = token_service.decode_token(token)
        user_id = payload.get("sub")
        if user_id is None: return None
        return await user_repo.get_by_id(int(user_id))
    except Exception:
        return None
