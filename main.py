from random import randint
from time import time

from redis.asyncio import Redis


class RateLimiter:
    def __init__(self, redis: Redis):
        self._redis = redis

    async def is_limited(
        self,
        ip_address: str,
        endpoint: str,
        max_requests: int,
        window_seconds: int,
    ) -> bool:
        """Checking for exceeding the user's request limit."""

        current_ms: float = time() * 1000
        window_start: float = current_ms - window_seconds * 1000

        key = f'rate_limiter:{endpoint}:{ip_address}'
        current_req = f'{current_ms}-{randint(0, 100_000)}'

        async with self._redis.pipeline() as pipe:
            await pipe.zremrangebyscore(key, 0, window_start)

            await pipe.zcard(key)
            await pipe.zadd(key, {current_req: current_ms})

            await pipe.expire(key, window_seconds)
            res: list = await pipe.execute()

        current_count: int = res[1]

        return current_count >= max_requests
