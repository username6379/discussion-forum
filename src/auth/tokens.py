import jwt
import hashlib
from src.base.config import Config
from uuid import uuid4
from src.base.utils import get_current_time
from fastapi import Response


def generate_access_token(user_tag: int) -> str:
    return jwt.encode(
        payload={
            'sub': user_tag,
            'exp': get_current_time() + Config.AUTHENTICATION_ACCESS_TOKEN_LIFETIME,
            'iat': get_current_time(),
            'aud': 'authentication_access'
        },
        key=Config.SECRET_KEY,
        algorithm='HS256'
    )


def generate_refresh_token_and_hash() -> tuple[str, str]:
    refresh_token = uuid4().hex
    return refresh_token, hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()


def attach_auth_cookies_to_response(response: Response, access_token: str, refresh_token: str):
    response.set_cookie(
        key='authentication_access_token',
        value=access_token,
        httponly=True,
        samesite='lax'
    )

    response.set_cookie(
        key='authentication_refresh_access_token',
        value=refresh_token,
        httponly=True,
        samesite='lax'
    )