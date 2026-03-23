from src.base.config import Config
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import DeclarativeBase


class SQLAlchemyBase(DeclarativeBase):
    pass


engine = create_async_engine(Config.DATABASE_URL)


async def get_database_session():
    session = AsyncSession(bind=engine)
    yield session
    await session.reset()
