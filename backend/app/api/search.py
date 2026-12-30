
from fastapi import APIRouter, Query

from backend.app.search.engine import search_documents

router = APIRouter(
    prefix="/search",
    tags=["Recherche"]
)


@router.get("/")
def rechercher(
    q: str = Query(..., min_length=1),
    language: str | None = None,
    document_type: str | None = None,
    category_id: int | None = Query(None, ge=1),
    technology_id: int | None = Query(None, ge=1),
    sort_by: str = Query("relevance", pattern="^(relevance|date)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):

    result = search_documents(
        query=q,
        limit=limit,
        page=page,
        language=language,
        document_type=document_type,
        category_id=category_id,
        technology_id=technology_id,
        sort_by=sort_by
    )

    return {
        "query": q,
        "total": result["total"],
        "page": page,
        "limit": limit,
        "results": result["results"]
    }
