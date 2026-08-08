# ФАЙЛ: app/application/use_cases/auth.py
from dataclasses import dataclass
from app.domain.entities import UserEntity
from app.domain.exceptions import UserAlreadyExistsError, InvalidCredentialsError
from app.application.interfaces import UserRepository, PasswordService, TokenService

@dataclass
class AuthDTO:
    username: str
    password: str

class RegisterUserUseCase:
    def __init__(self, user_repo: UserRepository, pwd_service: PasswordService):
        self.user_repo = user_repo
        self.pwd_service = pwd_service

    async def execute(self, dto: AuthDTO) -> UserEntity:
        existing = await self.user_repo.get_by_username(dto.username)
        if existing:
            raise UserAlreadyExistsError("Username already taken")
        
        hashed = self.pwd_service.hash(dto.password)
        new_user = UserEntity(id=None, username=dto.username, hashed_password=hashed)
        return await self.user_repo.create(new_user)

class LoginUserUseCase:
    def __init__(self, user_repo: UserRepository, pwd_service: PasswordService, token_service: TokenService):
        self.user_repo = user_repo
        self.pwd_service = pwd_service
        self.token_service = token_service

    async def execute(self, dto: AuthDTO) -> str:
        user = await self.user_repo.get_by_username(dto.username)
        if not user or not self.pwd_service.verify(dto.password, user.hashed_password):
            raise InvalidCredentialsError("Invalid credentials")
        
        return self.token_service.create_access_token({"sub": str(user.id)})
