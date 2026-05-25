from enum import Enum

from pydantic import BaseModel, Field, field_validator
from pydantic_mongo import PydanticObjectId


class BookStatus(str, Enum):
    available = "available"
    issued = "issued"


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    status: BookStatus
    release_year: int = Field(ge=1000, le=2100)

    @field_validator("title", "author", "description")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be blank")
        return value


class BookRead(BookCreate):
    id: PydanticObjectId = Field(alias="_id")

    model_config = {
        "populate_by_name": True,
        "json_encoders": {
            PydanticObjectId: str,
        },
    }