
from backend.app.database.connection import engine, Base

# Importer les modèles pour les enregistrer dans Base.metadata
from backend.app.models import (
    User,
    Category,
    Technology,
    Source,
    Document
)

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Les tables de DevSearch ont ete creees avec succes !")


if __name__ == "__main__":
    create_tables()
