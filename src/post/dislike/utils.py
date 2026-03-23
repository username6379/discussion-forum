from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from src.post.dislike.models import PostDislike


async def add_dislike(post_id: int, user_tag: str, database_session: AsyncSession):
    database_session.add(PostDislike(post_id=post_id, user_tag=user_tag))
    await database_session.commit()


async def remove_dislike(post_id: int, user_tag: str, database_session: AsyncSession):
    await database_session.execute(
        delete(PostDislike).where(PostDislike.post_id == post_id, PostDislike.user_tag == user_tag))
    await database_session.commit()


async def has_dislike_on_post(post_id: int, user_tag: str, database_session: AsyncSession) -> bool:
    query = select(PostDislike.post_id).where(PostDislike.post_id == post_id, PostDislike.user_tag == user_tag)
    return (await database_session.execute(query)).scalar() is not None
