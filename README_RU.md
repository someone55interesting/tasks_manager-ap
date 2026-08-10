🚀 FastAPI Clean Architecture — Task Manager

Асинхронный backend-сервис для управления задачами, построенный на Clean Architecture с использованием FastAPI, PostgreSQL и Redis.

✨ Features

* 🏗 Clean Architecture — Domain, Application, Infrastructure, Presentation
* 🔐 JWT Authentication + pwdlib
* 🛡 File validation через magic bytes
* ⚡ Redis caching с автоматической инвалидацией
* 🚦 Rate Limiting через Redis
* 🔌 WebSocket с аутентификацией
* ⏳ Background Tasks
* 🧹 Global Exception Handling
* 🧪 Unit & Integration Tests
* 🐳 Docker & Docker Compose

🛠 Tech Stack

Category	Technologies
Backend	FastAPI, Pydantic v2
Database	PostgreSQL, SQLAlchemy 2.0, Alembic
Cache	Redis
Security	JWT, pwdlib
Testing	Pytest, pytest-asyncio, aiosqlite, fakeredis
Infrastructure	Docker, Docker Compose, Nginx

📁 Project Structure

app/
├── domain/               # 🎯 Entities & business rules
├── application/          # ⚙️ Use Cases & interfaces
├── infrastructure/      # 🔌 Database, Redis, Storage
├── presentation/         # 🌐 REST API & WebSocket
├── core/                 # 🛠 Config, logging, rate limiter
└── schemas.py            # 📄 Pydantic schemas
alembic/                  # Database migrations
tests/                    # Unit & integration tests
nginx/                    # Reverse proxy config
docker-compose.yml        # Infrastructure

Architecture

Presentation
      ↓
Application
      ↓
Domain
      ↑
Infrastructure

Бизнес-логика не зависит от FastAPI, PostgreSQL или Redis.

🚀 Quick Start

1. Environment

Создайте .env в корне проекта:

DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/task_db
SYNC_DATABASE_URL=postgresql+psycopg2://postgres:password@db:5432/task_db
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
LOG_LEVEL=INFO

2. Run

docker-compose up -d --build

Миграции Alembic применяются автоматически при запуске.

3. API

* API: http://localhost:8000/api/v1/
* Swagger: http://localhost:8000/docs
* ReDoc: http://localhost:8000/redoc

🧪 Tests

Тесты можно запускать без Docker — используются SQLite in-memory и FakeRedis.

pip install -r requirements.txt
pip install pytest pytest-asyncio fakeredis aiosqlite httpx
pytest tests/ -v

Тестами покрыты:

* регистрация и авторизация;
* CRUD задач;
* Redis cache;
* загрузка и валидация файлов;
* JWT и разграничение доступа;
* попытки доступа к чужим ресурсам.

🏛 Architecture

Основной принцип проекта:

Router
   ↓
Use Case
   ↓
Domain
   ↓
Interface
   ↓
PostgreSQL / Redis / Storage

Это позволяет менять инфраструктуру, не затрагивая основную бизнес-логику.

⸻

Built with a focus on clean code, testability and scalability.
