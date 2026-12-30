
from sqlalchemy import Table, Column, Integer, ForeignKey

from backend.app.database.connection import Base


# Association entre les documents et les catégories
document_categories = Table(
    "document_categories",
    Base.metadata,
    Column(
        "document_id",
        Integer,
        ForeignKey("documents.id"),
        primary_key=True
    ),
    Column(
        "category_id",
        Integer,
        ForeignKey("categories.id"),
        primary_key=True
    )
)


# Association entre les documents et les technologies
document_technologies = Table(
    "document_technologies",
    Base.metadata,
    Column(
        "document_id",
        Integer,
        ForeignKey("documents.id"),
        primary_key=True
    ),
    Column(
        "technology_id",
        Integer,
        ForeignKey("technologies.id"),
        primary_key=True
    )
)
