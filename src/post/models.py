from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey
from datetime import datetime
from src.base.utils import get_current_time
from src.base.database import SQLAlchemyBase


class Post(SQLAlchemyBase):
    __tablename__ = 'post'

    category_id: Mapped[str] = mapped_column(ForeignKey('post_category.id'))
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    content: Mapped[str] = mapped_column(String(10_000), nullable=False)
    published_at: Mapped[datetime] = mapped_column(default=lambda: get_current_time())
    author_tag: Mapped[str] = mapped_column(ForeignKey('user.tag'))
    datetime_of_last_update: Mapped[datetime] = mapped_column(default=None, onupdate=lambda: get_current_time(), nullable=True)
