
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str


class AdminResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

    class Config:
        from_attributes = True
