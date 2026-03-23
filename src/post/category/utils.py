import re

from fastapi import HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.base.database import get_database_session
from src.post.category.models import PostCategory


def slugify(s):
    s = s.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    s = re.sub(r'^-+|-+$', '', s)
    return s


async def category_exist(category_slug: str, database_session: AsyncSession = Depends(get_database_session)):
    if await database_session.scalar(select(PostCategory.title).where(PostCategory.slug == category_slug)):
        raise HTTPException(status_code=404, detail='Category does not exist.')
