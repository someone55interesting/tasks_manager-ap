# Task Manager API

A FastAPI service for personal task lists. Create an account, sign in, and manage your tasks and image attachments through a versioned REST API.

[Русская документация](README_RU.md) · [API routes](app/presentation/api/) · [Integration tests](tests/)

## Run with Docker Compose

```bash
cp .env.example .env
# Replace SECRET_KEY in .env with a random value, for example from openssl rand -hex 32.
docker compose up --build
```

Open [Swagger UI](http://localhost/docs). The API container runs Alembic migrations during startup. The `/api/v1` routes are served through Nginx on port 80.

1. Register with `POST /api/v1/auth/register`.
2. Log in using the OAuth2 form at `POST /api/v1/auth/login`.
3. Use the access token to create, filter, update, and delete tasks. Upload PNG, JPEG, or WebP attachments up to 5 MB.

## Code map

- [Application](app/application/) defines task and authentication use cases and the interfaces they need.
- [Infrastructure](app/infrastructure/) implements database persistence, Redis caching, local file storage, and JWT handling.
- [Presentation](app/presentation/) connects FastAPI routes and dependencies to the use cases.
- [Tests](tests/) cover authentication, tasks, caching, and file uploads with an in-memory SQLite database and FakeRedis.

The task list is cached by user and query. Writes invalidate matching entries. The API can read from the database when Redis is unavailable. An entry that could not be invalidated expires after 60 seconds.

## Run tests locally

Python 3.12. Run from the repository root with a fresh virtual environment and the settings below.

```bash
python -m pip install -r requirements-dev.txt
export DATABASE_URL=sqlite+aiosqlite:///:memory:
export SYNC_DATABASE_URL=sqlite:///:memory:
export SECRET_KEY=local-test-key-only-change-in-live-environments
export ALGORITHM=HS256
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export REDIS_URL=redis://localhost:6379/0
python -m pytest -q
```
