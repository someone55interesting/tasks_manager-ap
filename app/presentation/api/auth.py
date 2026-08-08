# ФАЙЛ: app/presentation/api/auth.py
from typing import Annotated
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas import UserCreate, Token
from app.presentation.dependencies import UserRepoDep, PwdServiceDep, TokenServiceDep
from app.application.use_cases.auth import RegisterUserUseCase, LoginUserUseCase, AuthDTO
from app.core.rate_limit import RateLimiter

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
async def register(user: UserCreate, repo: UserRepoDep, pwd: PwdServiceDep):
    uc = RegisterUserUseCase(repo, pwd)
    # try..except больше нет, работает глобальный обработчик!
    new_user = await uc.execute(AuthDTO(username=user.username, password=user.password))
    return {"id": new_user.id, "username": new_user.username}

@router.post("/login", response_model=Token, dependencies=[Depends(RateLimiter("login", limit=5, window=60))])
async def login(repo: UserRepoDep, pwd: PwdServiceDep, tk: TokenServiceDep, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    uc = LoginUserUseCase(repo, pwd, tk)
    token = await uc.execute(AuthDTO(username=form_data.username, password=form_data.password))
    return {"access_token": token, "token_type": "bearer"}
