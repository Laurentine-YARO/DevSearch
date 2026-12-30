
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    url: Mapped[str] = mapped_column(String(1000), unique=True, nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="fr")
    document_type: Mapped[str] = mapped_column(String(50), default="html")

    source_id: Mapped[int | None] = mapped_column(
        ForeignKey("sources.id"),
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    source = relationship("Source", back_populates="documents")

    categories = relationship(
        "Category",
        secondary="document_categories",
        back_populates="documents"
    )

    technologies = relationship(
        "Technology",
        secondary="document_technologies",
        back_populates="documents"
    )
