from fastapi import Depends, APIRouter, Path, Response
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.utils import is_administrator, is_authenticated
from src.base.database import get_database_session
from src.base.database_query_utils import set_update_values
from src.post.category.models import PostCategory
from src.post.category.request_schemas import CategoryUpdateData, CategoryCreateData
from src.post.category.utils import slugify, category_exist
from sqlalchemy import delete, update

router = APIRouter(prefix='/category')


@router.post(
    path='',
    dependencies=[Depends(is_authenticated), Depends(is_administrator)]
)
async def create(
        data: CategoryCreateData,
        database_session: AsyncSession = Depends(get_database_session)
):
    slug = data.slug if data.slug else slugify(data.title)
    database_session.add(PostCategory(title=data.title, slug=slug))
    await database_session.commit()
    return Response(status_code=204)


@router.delete(
    path='/{category_id}',
    dependencies=[Depends(is_authenticated), Depends(is_administrator), Depends(category_exist)]
)
async def delete_category(
        category_id: str = Path(alias='category_slug'),
        database_session: AsyncSession = Depends(get_database_session)
):
    await database_session.execute(delete(PostCategory).where(PostCategory.id == category_id))
    return Response(status_code=204)


@router.put(
    path='/{category_id}',
    dependencies=[Depends(is_authenticated), Depends(is_administrator), Depends(category_exist)]
)
async def update_category(
        data: CategoryUpdateData,
        category_id: str = Path(),
        database_session: AsyncSession = Depends(get_database_session)
):
    query = set_update_values(update(PostCategory).where(PostCategory.id == category_id), data=data.model_dump())
    await database_session.execute(query)
    return Response(status_code=204)