from redis.asyncio import Redis
from src.base.config import Config

client = Redis(**Config.REDIS_CONNECTION_ARGS, max_connections=10)


async def get_redis_connection():
    yield client