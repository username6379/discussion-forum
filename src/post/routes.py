from fastapi import Depends, Query, APIRouter, Path, Response
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select, func, desc, update
from src.auth.models import User
from src.auth.utils import get_authenticated_user, is_authenticated, email_is_confirmed
from src.base.database import get_database_session
from src.base.database_query_utils import apply_pagination, apply_filters, set_update_values
from src.post.models import Post
from src.post.dislike.models import PostDislike
from src.post.like.models import PostLike
from src.post.request_schemas import PostPublishData, PostUpdateData
from src.post.utils import check_if_post_exist, is_post_author

from src.post.like.routes import router as PostLikeRouter
from src.post.dislike.routes import router as PostDislikeRouter
from src.post.category.routes import router as PostCategoryRouter

router = APIRouter(prefix='/post')
router.include_router(PostLikeRouter)
router.include_router(PostDislikeRouter)
router.include_router(PostCategoryRouter)


@router.post(
    path='',
    dependencies=[Depends(is_authenticated), Depends(email_is_confirmed)]
)
async def publish_post(
        data: PostPublishData,
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session)
):
    post = Post(title=data.title, content=data.content, author_tag=user.tag)
    database_session.add(post)
    await database_session.flush()
    await database_session.commit()
    return {'id': post.id}


@router.delete(
    path='/{post_id}',
    dependencies=[Depends(is_authenticated), Depends(check_if_post_exist), Depends(is_post_author)]
)
async def delete_post(
        post_id: int = Path(),
        database_session: AsyncSession = Depends(get_database_session)
):
    await database_session.execute(delete(Post).where(Post.id == post_id))
    return Response(status_code=204)


@router.put(
    path='/{post_id}',
    dependencies=[Depends(is_authenticated), Depends(check_if_post_exist), Depends(is_post_author)]
)
async def update_post(
        data: PostUpdateData,
        post_id: int = Path(),
        database_session: AsyncSession = Depends(get_database_session)
):
    query = set_update_values(update(Post).where(Post.id == post_id), {'title': data.title, 'content': data.content})
    await database_session.execute(query)
    return Response(status_code=204)


@router.get(
    path='/{post_id}',
    dependencies=[Depends(check_if_post_exist)]
)
async def get_post(
        post_id: str = Path(),
        user: User | None = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session)
):
    likes_count_subquery = select(func.count(PostLike)).where(PostLike.post_id == post_id).scalar_subquery()
    dislikes_count_subquery = select(func.count(PostDislike)).where(PostDislike.post_id == post_id).scalar_subquery()
    author_subquery = select(User.username).where(User.tag == Post.author_tag).scalar_subquery()

    if user:
        user_liked_post_subquery = (select(func.count(PostLike))
                                    .where(PostLike.post_id == post_id, PostLike.user_tag == user.tag).scalar_subquery())
        user_disliked_post_subquery = (select(func.count(PostDislike))
                                       .where(PostDislike.post_id == post_id,
                                              PostDislike.user_tag == user.tag).scalar_subquery())
        query = select(
            Post.title, Post.content, Post.published_at, Post.datetime_of_last_update,
            likes_count_subquery.label('likes'),
            dislikes_count_subquery.label('dislikes'), user_liked_post_subquery.label('liked'),
            user_disliked_post_subquery.label('disliked'),
            author_subquery.label('author')
        )

    else:
        query = select(
            Post.title, Post.content, Post.published_at, Post.datetime_of_last_update,
            likes_count_subquery.label('likes'),
            dislikes_count_subquery.label('dislikes'),
            author_subquery.label('author')
        )

    return JSONResponse(content={'data': (await database_session.execute(query)).mappings().fetchone()})


@router.get(path='')
async def get_posts(
        filters_expression: list[str] = Query(alias='filters'),
        current_page: int = Query(default=1),
        database_session: AsyncSession = Depends(get_database_session)
):
    query = apply_filters(
        [{'name': 'title', 'type': str}, {'name': 'author_id', 'type': str}, {'name': 'category_id', 'type': int}],
        filters_expression,
        Post,
        select(Post.title, Post.published_at).order_by(desc(Post.published_at))
    )
    query = apply_pagination(query=query, current_page=current_page)

    posts = []

    for row in (await database_session.execute(query)).mappings():
        posts.append(dict(row))

    return JSONResponse(content={'data': posts})
