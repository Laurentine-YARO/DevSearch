
from whoosh import index
from whoosh.qparser import MultifieldParser, OrGroup
from whoosh.query import Term, And
#from whoosh.qparser import QueryParserError

from backend.app.search.indexer import INDEX_DIR


def search_documents(
    query: str,
    limit: int = 10,
    page: int = 1,
    language: str | None = None,
    document_type: str | None = None,
    category_id: int | None = None,
    technology_id: int | None = None,
    sort_by: str = "relevance"
):
    """
    Recherche des documents informatiques dans l'index Whoosh.
    Les filtres sont facultatifs.
    """

    if not query or not query.strip():
        return {"total": 0, "results": []}

    if not index.exists_in(INDEX_DIR):
        return {"total": 0, "results": []}

    # Sécuriser les paramètres de pagination.
    limit = max(1, min(limit, 100))
    page = max(1, page)

    ix = index.open_dir(INDEX_DIR)

    parser = MultifieldParser(
        ["title", "content"],
        schema=ix.schema,
        group=OrGroup
    )

    try:
        parsed_query = parser.parse(query.strip())
    except Exception:
        return {"total": 0, "results": []}

    filters = [parsed_query]

    if language:
        filters.append(Term("language", language.lower()))

    if document_type:
        filters.append(Term("document_type", document_type.lower()))

    if category_id is not None:
        filters.append(Term("category_ids", str(category_id)))

    if technology_id is not None:
        filters.append(Term("technology_ids", str(technology_id)))

    final_query = And(filters)

    with ix.searcher() as searcher:

        if sort_by == "date":
            results = searcher.search_page(
                final_query,
                pagenum=page,
                pagelen=limit,
                sortedby="created_at",
                reverse=True
            )
        else:
            # Par défaut, Whoosh classe les résultats par pertinence.
            results = searcher.search_page(
                final_query,
                pagenum=page,
                pagelen=limit
            )

        results_data = []

        for result in results:
            try:
                excerpt = result.highlights("content")
            except Exception:
                excerpt = ""

            results_data.append({
                "document_id": int(result["document_id"]),
                "title": result.get("title", "Document sans titre"),
                "url": result.get("url", ""),
                "language": result.get("language", ""),
                "document_type": result.get("document_type", ""),
                "score": round(result.score, 4),
                "excerpt": excerpt or result.get("title", "")
            })

        return {
            "total": results.total,
            "results": results_data
        }
