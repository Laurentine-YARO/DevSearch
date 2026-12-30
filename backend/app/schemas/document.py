
from pydantic import BaseModel, HttpUrl, ConfigDict, Field
from datetime import datetime


class DocumentCreate(BaseModel):
    title: str
    url: HttpUrl
    content: str | None = None
    language: str = "fr"
    document_type: str = "html"
    source_id: int | None = None
    category_ids: list[int] = Field(default_factory=list)
    technology_ids: list[int] = Field(default_factory=list)


class DocumentResponse(BaseModel):
    id: int
    title: str
    url: str
    content: str | None
    language: str
    document_type: str
    source_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
