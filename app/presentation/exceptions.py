# ФАЙЛ: app/presentation/exceptions.py
from fastapi import Request
from fastapi.responses import JSONResponse

# Импортируем ТОЛЬКО доменные ошибки из слоя Domain
from app.domain.exceptions import (
    DomainException, 
    TaskNotFoundError, 
    AccessDeniedError, 
    InvalidFileSignatureError, 
    FileTooLargeError, 
    UserAlreadyExistsError, 
    InvalidCredentialsError
)

async def domain_exception_handler(request: Request, exc: DomainException):
    if isinstance(exc, TaskNotFoundError):
        status_code = 404
    elif isinstance(exc, AccessDeniedError):
        status_code = 403
    elif isinstance(exc, InvalidCredentialsError):
        status_code = 401
    elif isinstance(exc, (InvalidFileSignatureError, FileTooLargeError, UserAlreadyExistsError)):
        status_code = 400
    else:
        status_code = 400
        
    return JSONResponse(status_code=status_code, content={"detail": str(exc)})
