import uuid
from sqlalchemy import String, Integer, Text, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from db.database import Base
import enum


class BookStatus(str, enum.Enum):
    available = "available"
    issued = "issued"


class Book(Base):
    __tablename__ = "books"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    author: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[BookStatus] = mapped_column(Enum(BookStatus), nullable=False)
    release_year: Mapped[int] = mapped_column(Integer, nullable=False)
