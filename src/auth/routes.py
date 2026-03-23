import hashlib
import random
import jwt

from fastapi import HTTPException, Response, Cookie, Depends, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.models import User, AuthenticationRefreshToken
from src.auth.request_schemas import RegistrationData, LoginData, PasswordChangeData, PasswordResetData, \
    ConfirmEmailData
from src.auth.tokens import generate_access_token, generate_refresh_token_and_hash, attach_auth_cookies_to_response
from src.auth.utils import generate_password_hash, check_password_match, get_authenticated_user, is_authenticated, \
    get_refresh_token, email_is_not_confirmed
from sqlalchemy import select, delete, update
from src.base.config import Config
from src.base.database import get_database_session
from redis.asyncio import Redis
from src.base.email import send_message
from src.base.redis import get_redis_connection

router = APIRouter(prefix='/auth')


@router.post(path='/register')
async def register(
        data: RegistrationData,
        database_session: AsyncSession = Depends(get_database_session)
):
    password_hash = generate_password_hash(data.password)

    if (await database_session.execute(select(User.tag).where(User.username == data.username))).scalar():
        raise HTTPException(status_code=400,
                            detail='User with provided username already exists. Please choose another username.')

    user = User(username=data.username, tag=data.tag, email=data.email, password_hash=password_hash)
    database_session.add(user)
    await database_session.commit()
    return Response(status_code=204)


@router.post(path='/login')
async def login(
        data: LoginData,
        database_session: AsyncSession = Depends(get_database_session),
):
    user_tag, password_hash = (await database_session.execute(
        select(User.tag, User.password_hash).where(User.username == data.tag))).fetchone()

    # If user does not exist or password is incorrect
    if not user_tag or not check_password_match(data.password, password_hash=password_hash):
        raise HTTPException(status_code=400, detail='Incorrect credentials.')

    access_token = generate_access_token(user_tag)
    refresh_token, refresh_token_hash = generate_refresh_token_and_hash()
    database_session.add(AuthenticationRefreshToken(hash_value=refresh_token_hash, user_tag=user_tag))
    response = Response(status_code=204)
    attach_auth_cookies_to_response(response, access_token, refresh_token)
    return response


@router.post(path='/logout')
async def logout(
        access_token: str | None = Cookie(alias='authentication_access_token'),
        refresh_token: str | None = Depends(get_refresh_token),
        database_session: AsyncSession = Depends(get_database_session),
        blacklist: Redis = Depends(get_redis_connection)
):
    if access_token:
        try:
            jwt.decode(access_token, key=Config.SECRET_KEY, algorithms=['HS256'])
        except jwt.InvalidTokenError:
            pass
        else:
            await blacklist.setex(
                name=f'{access_token}:authentication_access_token',
                value=0,
                time=Config.AUTHENTICATION_ACCESS_TOKEN_LIFETIME.seconds
            )

    if refresh_token:
        refresh_token_hash_value = hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()
        await database_session.execute(
            delete(AuthenticationRefreshToken).where(AuthenticationRefreshToken.hash_value == refresh_token_hash_value)
        )
    elif not refresh_token and access_token:
        decoded_access_token = jwt.decode(access_token, key=Config.SECRET_KEY, algorithms=['HS256'])
        await database_session.execute(
            delete(AuthenticationRefreshToken).where(AuthenticationRefreshToken.user_tag == decoded_access_token['sub'])
        )

    response = Response(status_code=204)
    response.delete_cookie('authentication_access_token')
    response.delete_cookie('authentication_refresh_access_token')

    return Response(status_code=204)


@router.post(path='/refresh')
async def refresh(
        refresh_token: str | None = Depends(get_refresh_token),
        database_session: AsyncSession = Depends(get_database_session)
):
    if refresh_token:
        user_tag = (await database_session.execute(select(
            AuthenticationRefreshToken.user_tag
        ).where(
            AuthenticationRefreshToken.hash_value == hashlib.sha256(refresh_token.encode('utf-8')).hexdigest())
        )).scalar()

        access_token = generate_access_token(user_tag)
        refresh_token, refresh_token_hash = generate_refresh_token_and_hash()
        response = Response(status_code=204)
        attach_auth_cookies_to_response(response, access_token, refresh_token)
        return response

    raise HTTPException(detail='Invalid refresh token.', status_code=401)


@router.put('/password/change', dependencies=[Depends(is_authenticated)])
async def change_password(
        data: PasswordChangeData,
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session)
):
    if not check_password_match(data.current_password, user.password_hash):
        raise HTTPException(detail='Incorrect current password.', status_code=422)

    user.password_hash = generate_password_hash(data.new_password)
    await database_session.execute(
        update(User).values(User.password_hash == generate_password_hash(data.new_password)).where(User.tag == user.tag)
    )
    database_session.add(user)
    await database_session.commit()
    return Response(status_code=204)


@router.post('/email/confirm/request', dependencies=[Depends(is_authenticated), Depends(email_is_not_confirmed)])
async def request_email_confirmation_message(
        user: User = Depends(get_authenticated_user),
        redis_storage: Redis = Depends(get_redis_connection)
):
    # TODO limit requests per hour
    code = random.randint(100_000, 999_999)
    await redis_storage.setex(name=f'email_confirmation_code:{user.email}', value=code, time=3600)
    await send_message(
        subject='Email confirmation code',
        body=f'Code to confirm email: {code}',
        receiver=user.email
    )
    return Response(status_code=204)


@router.post('/email/confirm/', dependencies=[Depends(is_authenticated), Depends(email_is_not_confirmed)])
async def confirm_email(
        data: ConfirmEmailData,
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session),
        redis_storage: Redis = Depends(get_redis_connection)
):
    code = await redis_storage.get(f'email_confirmation_code:{user.email}')

    if not code or (code != data.code):
        raise HTTPException(status_code=400, detail='Invalid or expired code.')

    await database_session.execute(update(User).values(email_confirmed=True).where(User.tag == user.tag))
    return Response(status_code=204)



@router.post('/password/reset/request', dependencies=[Depends(is_authenticated)])
async def request_password_reset(
        user: User = Depends(get_authenticated_user),
        redis_storage: Redis = Depends(get_redis_connection)
):
    # TODO limit requests per hour
    code = random.randint(100_000, 999_999)
    await redis_storage.setex(name=f'password_reset_code:{user.email}', value=code, time=3600)
    await send_message(
        subject='Reset password code',
        body=f'Code to reset password: {code}',
        receiver=user.email
    )


@router.post('/password/reset', dependencies=[Depends(is_authenticated)])
async def reset_password(
        data: PasswordResetData,
        user: User = Depends(get_authenticated_user),
        database_session: AsyncSession = Depends(get_database_session),
        redis_storage: Redis = Depends(get_redis_connection)
):
    code = await redis_storage.get(f'password_reset_code:{user.email}')

    if not code or (code != data.code):
        raise HTTPException(status_code=400, detail='Incorrect or expired code.')

    await database_session.execute(
        update(User).values(User.password_hash == generate_password_hash(data.new_password)).where(User.tag == user.tag)
    )
    return Response(status_code=204)
