from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.base.database import SQLAlchemyBase


class PostDislike(SQLAlchemyBase):
    __tablename__ = 'post_dislike'

    post_id: Mapped[int] = mapped_column(ForeignKey('post.id'), primary_key=True)
    user_tag: Mapped[str] = mapped_column(ForeignKey('user.tag'), primary_key=True)
