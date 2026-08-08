# ФАЙЛ: app/infrastructure/security/jwt_auth.py
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from pwdlib import PasswordHash
from app.core.config import settings
from app.application.interfaces import PasswordService, TokenService

password_hash = PasswordHash.recommended()

class PasslibPasswordService(PasswordService):
    def hash(self, password: str) -> str: return password_hash.hash(password)
    def verify(self, plain: str, hashed: str) -> bool: return password_hash.verify(plain, hashed)

class JoseTokenService(TokenService):
    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    def decode_token(self, token: str) -> dict:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
