import json

import redis.asyncio as aioredis

from app.config import settings


class CacheManager:
    def __init__(self):
        self._redis: aioredis.Redis | None = None

    async def _get_client(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    async def get_cached_response(self, prompt_hash: str) -> dict | None:
        client = await self._get_client()
        value = await client.get(prompt_hash)
        if value is None:
            return None
        return json.loads(value)

    async def cache_response(
        self, prompt_hash: str, response: dict, ttl: int = 3600
    ) -> None:
        client = await self._get_client()
        await client.setex(prompt_hash, ttl, json.dumps(response))


cache_manager = CacheManager()
