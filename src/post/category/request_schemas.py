from pydantic import BaseModel as PydanticBase, Field


class CategoryCreateData(PydanticBase):
    title: str = Field(max_length=100)
    slug: str | None = Field(max_length=200)


class CategoryUpdateData(PydanticBase):
    title: str | None = Field(max_length=100)
    slug: str | None = Field(max_length=200)
