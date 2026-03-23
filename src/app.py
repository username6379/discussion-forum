from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

from src.base import config

application = FastAPI()


@asynccontextmanager
async def lifespan():

    yield

    from src.base.database import engine as sqlalchemy_engine
    from src.base.redis import client as redis_client

    await sqlalchemy_engine.dispose()
    await redis_client.aclose()

from src.base import exceptions_handlers

from src.auth.routes import router as AuthRouter
from src.post.routes import router as PostRouter

application.include_router(AuthRouter)
application.include_router(PostRouter)


