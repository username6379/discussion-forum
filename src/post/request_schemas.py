from pydantic import BaseModel as PydanticBase, Field


class PostPublishData(PydanticBase):
    title: str = Field(max_length=300)
    content: str = Field(max_length=10_000)


class PostUpdateData(PydanticBase):
    title: str | None = Field(max_length=300)
    content: str | None = Field(max_length=10_000)
