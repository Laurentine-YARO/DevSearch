
from pydantic import BaseModel


class SearchResult(BaseModel):
    document_id: int
    title: str
    url: str
    language: str
    document_type: str
    score: float
    excerpt: str


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResult]
