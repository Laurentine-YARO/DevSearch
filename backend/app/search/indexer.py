
import os

from whoosh import index
from whoosh.fields import Schema, ID, TEXT, KEYWORD, DATETIME

from backend.app.models.document import Document
from backend.app.database.connection import SessionLocal


INDEX_DIR = "index"

schema = Schema(
    document_id=ID(stored=True, unique=True),
    title=TEXT(stored=True),
    content=TEXT(stored=True),
    url=ID(stored=True),
    language=ID(stored=True),
    document_type=ID(stored=True),
    category_ids=KEYWORD(stored=True, commas=True),
    technology_ids=KEYWORD(stored=True, commas=True),
    created_at=DATETIME(stored=True)
)

def get_or_create_index():
    os.makedirs(INDEX_DIR, exist_ok=True)

    if index.exists_in(INDEX_DIR):
        return index.open_dir(INDEX_DIR)

    return index.create_in(INDEX_DIR, schema)


def document_to_index(writer, document):
    writer.update_document(
        document_id=str(document.id),
        title=document.title or "",
        content=document.content or "",
        url=document.url or "",
        language=document.language or "fr",
        document_type=document.document_type or "html",
        category_ids=",".join(
            str(category.id) for category in document.categories
        ),
        technology_ids=",".join(
            str(technology.id) for technology in document.technologies
        ),
        created_at=document.created_at
    )


def index_document(document):
    ix = get_or_create_index()

    writer = ix.writer()

    document_to_index(writer, document)

    writer.commit()


def rebuild_index():
    os.makedirs(INDEX_DIR, exist_ok=True)

    db = SessionLocal()

    try:
        ix = index.create_in(INDEX_DIR, schema)
        documents = db.query(Document).all()

        writer = ix.writer()

        for document in documents:
            document_to_index(writer, document)

        writer.commit()

        return len(documents)

    finally:
        db.close()
