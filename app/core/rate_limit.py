# ФАЙЛ: app/core/rate_limit.py
from fastapi import HTTPException, Request
from app.infrastructure.cache.redis_service import redis_client

async def rate_limit(key: str, limit: int = 5, window: int = 60):
    redis_key = f"rate_limit:{key}"
    count = await redis_client.incr(redis_key)
    if count == 1: await redis_client.expire(redis_key, window)
    if count > limit:
        ttl = await redis_client.ttl(redis_key)
        raise HTTPException(status_code=429, detail=f"Too many requests. Try again in {ttl} seconds.")

class RateLimiter:
    def __init__(self, key_prefix: str, limit: int = 5, window: int = 60):
        self.key_prefix = key_prefix
        self.limit = limit
        self.window = window
    async def __call__(self, request: Request):
        forwarded = request.headers.get("X-Forwarded-For")
        client_ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
        key = f"{self.key_prefix}:{client_ip}"
        await rate_limit(key=key, limit=self.limit, window=self.window)
