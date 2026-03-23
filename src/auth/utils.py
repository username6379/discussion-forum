import hashlib
import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.params import Cookie
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.base.config import Config
from src.base.database import get_database_session
from src.auth.models import User, AuthenticationRefreshToken
from string import punctuation

from src.base.utils import get_current_time


def check_password_strength(password: str) -> list[str]:
    errors = []

    if len(password) < 8:
        errors.append('Must be at least 8 characters.')
    elif len(password) > 32:
        errors.append('Can not be longer than 32 characters.')

    # must contain
    contains_digit = False
    contains_special = False
    contains_letter = False


    for character in password:
        if character.isalpha():
            contains_letter = True
        elif character in punctuation:
            contains_special = True
        elif character.isdigit():
            contains_digit = True

    if not contains_letter:
        errors.append('Must contain at least 1 letter.')
    if not contains_special:
        errors.append(f'Must contain at least 1 special character: {punctuation}')
    if not contains_digit:
        errors.append('Must contain at least 1 digit')

    return errors


def check_password_match(plain_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password=plain_password.encode('utf-8'), hashed_password=password_hash.encode('utf-8'))


def generate_password_hash(plain_password: str):
    return bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt())


async def get_authenticated_user(
        access_token: str = Cookie('authentication_access_token'),
        database_session: AsyncSession = Depends(get_database_session)
) -> User | None:
    try:
        decoded_token = jwt.decode(access_token, key=Config.SECRET_KEY, algorithms=['HS256'])
    except jwt.InvalidTokenError:
        return None

    username = decoded_token['sub']
    return await database_session.scalar(select(User).where(User.username == username))


async def get_refresh_token(
        token: str = Cookie(alias='authentication_refresh_access_token'),
        database_session: AsyncSession = Depends(get_database_session)
):
    """ Return refresh token if it exists in cookies request, in database, and if it didn't expire """
    if token:
        hash_value = hashlib.sha256(token.encode('utf-8')).hexdigest()
        created_at = (await database_session.execute(
            select(AuthenticationRefreshToken.created_at).where(AuthenticationRefreshToken.hash_value == hash_value)
        )).scalar()

        if created_at + Config.AUTHENTICATION_REFRESH_TOKEN_LIFETIME > get_current_time():
            return token

    return None


def is_authenticated(user: User | None = Depends(get_authenticated_user)):
    if not user:
        raise HTTPException(status_code=401, detail='Authentication required.')


def is_administrator(user: User = Depends(get_authenticated_user)):
    if not user.is_administrator:
        raise HTTPException(status_code=403, detail='Administrator only.')


def email_is_not_confirmed(user: User = Depends(get_authenticated_user)):
    if user.email_confirmed:
        raise HTTPException(status_code=403, detail='Email is confirmed.')


def email_is_confirmed(user: User = Depends(get_authenticated_user)):
    if not user.email_confirmed:
        raise HTTPException(status_code=403, detail='Need to confirm email.')