# ФАЙЛ: app/infrastructure/cache/redis_service.py
import redis.asyncio as redis
from app.core.config import settings
from app.core.logger import logger
from app.application.interfaces import CacheService

redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

class RedisCacheService(CacheService):
    async def get_tasks(self, cache_key: str) -> str | None:
        val = await redis_client.get(cache_key)
        if val: logger.info(f"Cache HIT: {cache_key}")
        else: logger.info(f"Cache MISS: {cache_key}")
        return val

    async def set_tasks(self, cache_key: str, data: str, ttl: int) -> None:
        await redis_client.set(cache_key, data, ex=ttl)
        logger.info(f"Cache SET: {cache_key}")

    async def invalidate_user_tasks(self, user_id: int) -> None:
        pattern = f"user:{user_id}:tasks:*"
        keys = [key async for key in redis_client.scan_iter(match=pattern)]
        if keys:
            await redis_client.delete(*keys)
            logger.info(f"Cache invalidated for user {user_id}. Cleared {len(keys)} keys.")
