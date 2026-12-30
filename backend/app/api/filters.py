
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.category import Category
from backend.app.models.technology import Technology

router = APIRouter(prefix="/filters", tags=["Filtres"])


@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    categories = (
        db.query(Category)
        .order_by(Category.name.asc())
        .all()
    )

    return [
        {
            "id": category.id,
            "name": category.name,
            "description": category.description
        }
        for category in categories
    ]


@router.get("/technologies")
def get_technologies(db: Session = Depends(get_db)):
    technologies = (
        db.query(Technology)
        .order_by(Technology.name.asc())
        .all()
    )

    return [
        {
            "id": technology.id,
            "name": technology.name,
            "description": technology.description
        }
        for technology in technologies
    ]
