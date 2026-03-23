from fastapi import APIRouter, Depends, Response, Path
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.models import User
from src.auth.utils import get_authenticated_user, is_authenticated, email_is_confirmed
from src.base.database import get_database_session
from src.post.dislike.utils import add_dislike, has_dislike_on_post, remove_dislike
from src.post.like.utils import has_like_on_post, remove_like
from src.post.utils import check_if_post_exist

router = APIRouter(prefix='/{post_id}/dislike')


@router.post(
    path='',
    dependencies=[Depends(check_if_post_exist), Depends(is_authenticated), Depends(email_is_confirmed)]
)
async def dislike_post(
        post_id: int = Path(),
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session)
):
    if has_like_on_post(post_id, user.tag, database_session):
        await remove_like(post_id, user.tag, database_session)
        await add_dislike(post_id, user.tag, database_session)
        return Response(status_code=200, content='Post successfully disliked.')
    elif not has_dislike_on_post(post_id, user.tag, database_session):
        await add_dislike(post_id, user.tag, database_session)
        return Response(status_code=200, content='Post successfully disliked.')
    else:
        await remove_dislike(post_id, user.tag, database_session)
        return Response(status_code=200, content='Dislike successfully removed from post.')
