
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.app.core.config import settings


# Connexion à PostgreSQL
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)


# Gestion des sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Classe de base des modèles
class Base(DeclarativeBase):
    pass


# Fournir une session aux routes API
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
