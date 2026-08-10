🚀 **FastAPI Clean Architecture Task Manager**
Этот проект — современный backend-сервис для управления задачами, разработанный со строгим соблюдением принципов Clean Architecture (Hexagonal Architecture).

Проект создан для демонстрации production-ready подходов к разработке, включая грамотное разделение ответственности, безопасность, продвинутую работу с базами данных, кэширование и тестирование.

✨ **Ключевые архитектурные решения и фичи**
 * 🏗 Clean Architecture: Бизнес-логика полностью изолирована от фреймворка и базы данных через интерфейсы (Protocol). Слои разделены на: Domain, Application, Infrastructure и Presentation.
 * 🛡 Продвинутая безопасность: JWT-авторизация (с использованием современной библиотеки pwdlib). Валидация загружаемых файлов (проверка magic bytes на уровне байтов, а не просто по расширению). Rate Limiter для защиты API от DDoS и брутфорса (реализован через Redis).
 * ⚡ Высокая производительность: Полностью асинхронный стек (FastAPI, SQLAlchemy 2.0, asyncpg). Умное кэширование списков задач в Redis с автоматической инвалидацией при изменениях.
 * 🔌 Real-time взаимодействие: Настроенный WebSocket-сервер с аутентификацией для двусторонней связи.
 * ⏳ Фоновые задачи: Использование встроенных BackgroundTasks FastAPI для логирования, с заложенной инфраструктурой для масштабирования через Celery.
 * 🧹 Глобальная обработка ошибок: Исключения доменного слоя перехватываются централизованно, что делает код роутеров абсолютно чистым (без блоков try-except).
 
🛠 **Стек технологий**
 * Web Framework: FastAPI, Pydantic v2
 * Database & ORM: PostgreSQL, SQLAlchemy 2.0 (async), Alembic
 * Caching & Rate Limiting: Redis, aioredis
 * Security: Jose (JWT), pwdlib
 * Testing: Pytest, pytest-asyncio, aiosqlite (in-memory БД для тестов), fakeredis
 * Infrastructure: Docker, Docker Compose, Nginx

🚀 **Быстрый старт (через Docker)**
1. Подготовка окружения
Клонируйте репозиторий и создайте файл .env в корне проекта (рядом с docker-compose.yml):
DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/task_db
SYNC_DATABASE_URL=postgresql+psycopg2://postgres:password@db:5432/task_db
REDIS_URL=redis://redis:6379/0

SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
LOG_LEVEL=INFO

2. Запуск приложения
Запустите все сервисы одной командой (БД, Redis, Backend и Nginx):
docker-compose up -d --build

> При старте контейнера миграции базы данных (alembic upgrade head) будут применены автоматически.
> 
Доступные адреса:
 * API: http://localhost:8000/api/v1/
 * Swagger UI документация: http://localhost:8000/docs

📁**Структура проекта**

Проект разбит на независимые слои, зависимости направлены строго внутрь (к доменному слою):

├── app/
│   ├── domain/               # 🎯 Ядро: Сущности (Entities) и доменные ошибки
│   ├── application/          # ⚙️ Use Cases: Бизнес-логика и интерфейсы (Ports)
│   ├── infrastructure/       # 🔌 Адаптеры: База данных, Redis, локальное хранилище
│   ├── presentation/         # 🌐 API: FastAPI роутеры, зависимости (Depends) и WebSocket
│   ├── core/                 # 🛠 Конфигурация, логгер, rate-limiter
│   └── schemas.py            # 📄 Pydantic схемы
├── alembic/                  # Миграции структуры БД
├── tests/                    # Интеграционные и unit тесты
├── nginx/                    # Конфигурация reverse-proxy
└── docker-compose.yml        # Инфраструктура

🧪 Тестирование
В проекте настроена мощная тестовая среда. Интеграционные тесты работают без необходимости поднимать Docker: используются SQLite in-memory и FakeRedis.
Для запуска тестов локально выполните команды:
pip install -r requirements.txt
pip install pytest pytest-asyncio fakeredis aiosqlite httpx
pytest tests/ -v

Тесты полностью покрывают:
 * Регистрацию и аутентификацию (включая обработку дубликатов).
 * CRUD операции с задачами (включая проверку кэша Redis).
 * Загрузку файлов (успешная загрузка и блокировка файлов с поддельными сигнатурами).
 * Безопасность и разграничение доступа (попытки доступа к чужим ресурсам).
Спроектировано с упором на качество кода и масштабируемость.
