# ФАЙЛ: app/infrastructure/cache/redis_service.py
import redis.asyncio as redis
from redis.exceptions import RedisError
from app.core.config import settings
from app.core.logger import logger
from app.application.interfaces import CacheService

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

class RedisCacheService(CacheService):
    async def get_tasks(self, cache_key: str) -> str | None:
        try:
            value = await redis_client.get(cache_key)
        except RedisError:
            logger.warning("Task cache unavailable; reading tasks from the database")
            return None
        logger.debug("Task cache hit: %s", value is not None)
        return value

    async def set_tasks(self, cache_key: str, data: str, ttl: int) -> None:
        try:
            await redis_client.set(cache_key, data, ex=ttl)
        except RedisError:
            logger.warning("Task cache unavailable; skipping cache write")

    async def invalidate_user_tasks(self, user_id: int) -> None:
        try:
            keys = [key async for key in redis_client.scan_iter(match=f"user:{user_id}:tasks:*")]
            if keys:
                await redis_client.delete(*keys)
        except RedisError:
            logger.warning("Could not invalidate cached tasks for user %s", user_id)
