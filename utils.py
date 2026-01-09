from functools import lru_cache
from typing import Annotated

from fastapi import Request, Depends, status, HTTPException
from redis.asyncio import Redis

from main import RateLimiter


@lru_cache
def get_redis() -> Redis:
    return Redis(host='localhost', port=6379)


@lru_cache
def get_rate_limiter() -> RateLimiter:
    return RateLimiter(get_redis())


def rate_limiter_factory(
    endpoint: str,
    max_requests: int,
    window_seconds: int,
):
    async def deps(
        request: Request,
        rate_limiter: Annotated[RateLimiter, Depends(get_rate_limiter)]
    ):
        ip_address: str = request.client.host

        limited: bool = await rate_limiter.is_limited(
            ip_address=ip_address,
            endpoint=endpoint,
            max_requests=max_requests,
            window_seconds=window_seconds,
        )

        if limited:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail='Exceeded the number of requests',
            )

    return deps


# limiters depends
rate_limiter_easy = rate_limiter_factory('easy', 5, 5)
rate_limiter_hard = rate_limiter_factory('hard', 3, 10)
