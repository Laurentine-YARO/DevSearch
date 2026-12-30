
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.document import Document
from backend.app.models.category import Category
from backend.app.models.technology import Technology
from backend.app.models.source import Source
from backend.app.security.dependencies import get_current_admin
from backend.app.search.indexer import rebuild_index
from backend.app.crawler.crawler import crawl_all_sources

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
    dependencies=[Depends(get_current_admin)]
)


@router.get("/stats")
def statistiques(db: Session = Depends(get_db)):
    return {
        "documents": db.query(Document).count(),
        "pdf": db.query(Document).filter(
            Document.document_type == "pdf"
        ).count(),
        "html": db.query(Document).filter(
            Document.document_type == "html"
        ).count(),
        "sources": db.query(Source).count(),
        "sources_actives": db.query(Source).filter(
            Source.is_active.is_(True)
        ).count(),
        "categories": db.query(Category).count(),
        "technologies": db.query(Technology).count()
    }


@router.post("/reindex")
def reindexer(background_tasks: BackgroundTasks):
    background_tasks.add_task(rebuild_index)
    return {"message": "La reconstruction de l'index a été lancée."}


@router.post("/crawl")
def lancer_crawler(background_tasks: BackgroundTasks):
    background_tasks.add_task(crawl_all_sources, max_pages=5)
    return {"message": "La collecte automatique a été lancée."}
