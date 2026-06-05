import redis.asyncio as aioredis
import json
from app.core.config import settings

_redis = None


async def get_redis():
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


async def cache_get(key: str):
    r = await get_redis()
    val = await r.get(key)
    return json.loads(val) if val else None


async def cache_set(key: str, value: dict, ttl: int = settings.CACHE_TTL):
    r = await get_redis()
    await r.setex(key, ttl, json.dumps(value))
