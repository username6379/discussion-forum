from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, ForeignKey
from datetime import datetime
from src.base.database import SQLAlchemyBase
from src.base.utils import get_current_time


class User(SQLAlchemyBase):
    __tablename__ = 'user'

    tag: Mapped[str] = mapped_column(String(39), primary_key=True)
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column(String(256), unique=True, index=True)
    email_confirmed: Mapped[bool] = mapped_column(default=False)
    password_hash: Mapped[str] = mapped_column(String(200))
    is_administrator: Mapped[bool] = mapped_column(default=False)


class AuthenticationRefreshToken(SQLAlchemyBase):
    __tablename__ = 'authentication_refresh_token'

    """ The reason to store hash of refresh token instead of just plain token is if the database gets compromised,
    the attacker doesn't know real refresh tokens so he can't use them to generate new authentication tokens """
    hash_value: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=lambda: get_current_time())
    user_tag: Mapped[int] = mapped_column(ForeignKey('user.tag'))