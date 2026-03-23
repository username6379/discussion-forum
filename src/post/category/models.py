from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
from src.base.database import SQLAlchemyBase


class PostCategory(SQLAlchemyBase):
    __tablename__ = 'post_category'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100))
    slug: Mapped[str] = mapped_column(String(200), unique=True)
