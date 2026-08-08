import os
import sys
from logging.config import fileConfig

# 1. СНАЧАЛА КОРРЕКТИРУЕМ ПУТИ PYTHON (Перенесено в самый верх)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import engine_from_config, pool
from alembic import context

# 2. ИСПРАВЛЕННЫЕ ИМПОРТЫ ИЗ ВАШЕЙ СТРУКТУРЫ ПРОЕКТА
from app.core.config import settings
from app.infrastructure.db.database import Base  # Путь изменен на правильный
from app.infrastructure.db import models  # Путь изменен для автогенерации моделей # noqa

# this is the Alembic Config object
config = context.config

config.set_main_option("sqlalchemy.url", settings.SYNC_DATABASE_URL)

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# target metadata for autogenerate
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
