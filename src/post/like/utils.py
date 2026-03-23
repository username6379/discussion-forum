from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.post.like.models import PostLike


async def add_like(post_id: int, user_tag: str, database_session: AsyncSession):
    database_session.add(PostLike(post_id=post_id, user_tag=user_tag))
    await database_session.commit()


async def remove_like(post_id: int, user_tag: str, database_session: AsyncSession):
    await database_session.execute(
        delete(PostLike).where(PostLike.post_id == post_id, PostLike.user_tag == user_tag)
    )

async def has_like_on_post(post_id: int, user_tag: str, database_session: AsyncSession) -> bool:
    query = select(PostLike.post_id).where(PostLike.post_id == post_id, PostLike.user_tag == user_tag)
    return (await database_session.execute(query)).scalar() is not None