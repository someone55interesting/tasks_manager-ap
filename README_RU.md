# Task Manager API

API на FastAPI для личных задач. После регистрации можно создавать и фильтровать задачи, загружать изображения и работать со списком через REST API.

## Запуск

```bash
cp .env.example .env
# Задайте случайное значение SECRET_KEY в .env.
docker compose up --build
```

[Swagger UI](http://localhost/docs) открывается через Nginx. При старте контейнера API применяет миграции Alembic.

1. Зарегистрируйтесь через `POST /api/v1/auth/register`.
2. Войдите через `POST /api/v1/auth/login`.
3. Используйте токен для работы с задачами и изображениями PNG, JPEG или WebP размером до 5 МБ.

[Сценарии приложения](app/application/) зависят от интерфейсов, а [инфраструктура](app/infrastructure/) реализует работу с БД, Redis и файловым хранилищем. [Интеграционные тесты](tests/) используют SQLite в памяти и FakeRedis. Команды для локального запуска тестов приведены в [английском README](README.md#run-tests-locally).
