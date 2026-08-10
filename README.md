
# 🚀 FastAPI Clean Architecture Task Manager

🇷🇺 *[Читать на русском языке](README_RU.md)*

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_2.0-D71F00?style=for-the-badge&logo=sqlalchemy)

This project is a modern, robust backend service for task management, built with a strict adherence to **Clean Architecture (Hexagonal Architecture)** principles. 

It is designed as a production-ready showcase of modern backend development practices, emphasizing separation of concerns, security, advanced database usage, caching, and comprehensive testing.

---

## ✨ Key Features & Architecture

* 🏗 **Clean Architecture:** Business logic is entirely isolated from frameworks and databases via interfaces (`Protocol`). The project is cleanly divided into Domain, Application, Infrastructure, and Presentation layers.
* 🛡 **Advanced Security:**
  * JWT-based authentication using the modern `pwdlib` library.
  * Secure file uploads: Validation is performed at the byte level (**Magic Bytes** checking) rather than relying on easily spoofable file extensions.
  * API Rate Limiting to prevent DDoS and brute-force attacks (backed by Redis).
* ⚡ **High Performance:** 
  * Fully asynchronous stack (FastAPI, SQLAlchemy 2.0, asyncpg).
  * Smart caching for task lists using **Redis** with automatic cache invalidation upon data mutations.
* 🔌 **Real-time Communication:** Authenticated WebSocket server for bi-directional communication.
* ⏳ **Background Processing:** Utilizes FastAPI's `BackgroundTasks` for lightweight operations (e.g., logging), with an established structural foundation for scaling up via **Celery**.
* 🧹 **Global Error Handling:** Domain-level exceptions are caught globally, resulting in exceptionally clean API routers (no cluttered `try-except` blocks).

---

## 🛠 Tech Stack

* **Web Framework:** FastAPI, Pydantic v2
* **Database & ORM:** PostgreSQL, SQLAlchemy 2.0 (async), Alembic
* **Caching & Rate Limiting:** Redis, aioredis
* **Security:** Jose (JWT), pwdlib
* **Testing:** Pytest, pytest-asyncio, aiosqlite (in-memory DB for tests), fakeredis
* **Infrastructure:** Docker, Docker Compose, Nginx

---

## 🚀 Quick Start (Docker)

### 1. Environment Setup
Clone the repository and create a `.env` file in the root directory (next to `docker-compose.yml`):

```ini
DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/task_db
SYNC_DATABASE_URL=postgresql+psycopg2://postgres:password@db:5432/task_db
REDIS_URL=redis://redis:6379/0

SECRET_KEY=your_super_secret_key_here_change_in_production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
LOG_LEVEL=INFO

2. Run the Application
Start all services (Database, Redis, API, and Nginx reverse-proxy) with a single command:
docker-compose up -d --build

> Database migrations (alembic upgrade head) are automatically applied when the API container starts.
> 
 * API Base URL: http://localhost:8000/api/v1/
 * Swagger UI Documentation: http://localhost:8000/docs
📁 Project Structure
Dependencies point strictly inwards towards the Domain layer, ensuring a highly decoupled and testable codebase:
├── app/
│   ├── domain/               # 🎯 Core: Entities and Domain Exceptions
│   ├── application/          # ⚙️ Use Cases: Business logic and Interfaces (Ports)
│   ├── infrastructure/       # 🔌 Adapters: Database, Redis, Local Storage implementations
│   ├── presentation/         # 🌐 API: FastAPI Routers, Dependencies, WebSockets
│   ├── core/                 # 🛠 Configuration, Logging, Rate Limiter
│   └── schemas.py            # 📄 Pydantic schemas (Contracts)
├── alembic/                  # Database migrations
├── tests/                    # Integration and Unit tests
├── nginx/                    # Reverse-proxy configuration
└── docker-compose.yml        # Container orchestration

🧪 Testing
The project features a powerful testing environment. Integration tests run seamlessly without needing Docker by utilizing SQLite in-memory and FakeRedis.
To run tests locally:
# Install dependencies
pip install -r requirements.txt
pip install pytest pytest-asyncio fakeredis aiosqlite httpx

# Run the test suite
pytest tests/ -v

The test suite covers:
 * Registration and authentication (including duplicate handling).
 * Task CRUD operations (including Redis cache hit/miss validation).
 * File uploads (successful uploads and rejection of files with spoofed signatures).
 * Security and authorization boundaries (e.g., preventing access to other users' resources).
Designed and built with a focus on code quality, scalability, and modern backend engineering standards.

### Как это использовать на GitHub:
1. Создай файл `README.md` и вставь туда этот английский текст.
2. Создай файл `README_RU.md` и вставь туда русский текст из моего предыдущего сообщения.
3. Сделай коммит и отправь на GitHub. 

Теперь иностранные HR или автоматические сканеры увидят крутой международный профиль, а российский лид с удовольствием кликнет на бейдж "Читать на русском языке" и прочтет всё на родном языке.

