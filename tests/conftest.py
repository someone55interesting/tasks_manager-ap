import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
import sqlalchemy
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from unittest.mock import patch
import fakeredis.aioredis

from app.main import app
from app.infrastructure.db.database import Base, get_db

# 1. Настройка изолированной тестовой БД (SQLite in-memory)
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=sqlalchemy.pool.StaticPool, # Важно для SQLite в памяти!
)
TestingSessionLocal = async_sessionmaker(
    autocommit=False, autoflush=False, bind=engine_test, class_=AsyncSession, expire_on_commit=False
)

# 2. Фикстура для базы данных (Создает таблицы перед каждым тестом и удаляет после)
@pytest_asyncio.fixture(scope="function")
async def db_session():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestingSessionLocal() as session:
        yield session
        
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# 3. Фикстура для подмены зависимостей (Dependency Override) в FastAPI
@pytest_asyncio.fixture(scope="function")
async def client(db_session):
    # Подменяем зависимость get_db на нашу тестовую сессию
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # Подменяем настоящий Redis на FakeRedis, чтобы тесты не зависели от Docker
    fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    
    # Мокаем Redis во всех местах, где он используется напрямую
    with patch("app.infrastructure.cache.redis_service.redis_client", fake_redis), \
         patch("app.core.rate_limit.redis_client", fake_redis), \
         patch("app.main.redis_client", fake_redis):
         
        # Используем localhost вместо test, чтобы не срабатывал TrustedHostMiddleware
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://localhost") as ac:
            yield ac
            
    app.dependency_overrides.clear()

# 4. Вспомогательная фикстура: авторизованный клиент
@pytest_asyncio.fixture(scope="function")
async def authorized_client(client: AsyncClient):
    # Регистрируем пользователя с учетом версионирования API /api/v1
    user_data = {"username": "testuser", "password": "securepassword"}
    await client.post("/api/v1/auth/register", json=user_data)
    
    # Логинимся с учетом версионирования API /api/v1
    login_response = await client.post(
        "/api/v1/auth/login", 
        data={"username": "testuser", "password": "securepassword"}
    )
    token = login_response.json()["access_token"]
    
    # Добавляем токен в заголовки клиента
    client.headers = {"Authorization": f"Bearer {token}"}
    return client
