from contextlib import asynccontextmanager

from fastapi import FastAPI, status, Body, Depends

from utils import get_redis, rate_limiter_easy, rate_limiter_hard


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = get_redis()
    await redis.ping()
    print('Redis work')

    yield

    await redis.aclose()
    print('Redis disabled')


app = FastAPI(lifespan=lifespan)


@app.post(
    '/example_endpoint_easy',
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limiter_easy)],
)
async def example_easy(
    data: str = Body(embed=True),
) -> dict:
    """Example of using a limiter 1."""
    ...
    return {'ok': True}


@app.post(
    '/example_endpoint_hard',
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limiter_hard)],
)
async def example_hard(
    data: str = Body(embed=True),
) -> dict:
    """Example of using a limiter 2."""
    ...
    return {'ok': True}
