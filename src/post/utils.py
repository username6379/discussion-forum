from fastapi import Depends, Path, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.auth.models import User
from src.auth.utils import get_authenticated_user
from src.base.database import get_database_session
from src.post.models import Post


async def check_if_post_exist(post_id: int = Path(), database_session: AsyncSession = Depends(get_database_session)):
    if database_session.scalar(select(Post.id).where(Post.id == post_id)) is None:
        raise HTTPException(status_code=404, detail='Post not found.')


async def is_post_author(
        post_id: int,
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session)
):
    if not await database_session.scalar(select(Post.id).where(Post.id == post_id, Post.author_tag == user.tag)):
        raise HTTPException(status_code=403, detail='You are not author of post.')
