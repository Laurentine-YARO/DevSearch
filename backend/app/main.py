
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from backend.app.api.search import router as search_router
from fastapi.staticfiles import StaticFiles
from backend.app.api.auth import router as auth_router
from backend.app.api.filters import router as filters_router

from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.app.api.admin import router as admin_router
from backend.app.database.connection import engine
from backend.app.api.documents import router as documents_router
from fastapi.responses import FileResponse
from pathlib import Path
app = FastAPI(
    title="DevSearch",
    description="Moteur de recherche spÃ©cialisÃ© dans les ressources informatiques.",
    version="1.0.0"
)
BASE_DIR = Path(__file__).resolve().parents[2]

FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)
Path("data/documents").mkdir(parents=True, exist_ok=True)

app.mount(
    "/files",
    StaticFiles(directory="data/documents"),
    name="files"
)

# Enregistrement des routes Documents
app.include_router(documents_router)
app.include_router(search_router)
app.include_router(auth_router)
app.include_router(filters_router)
app.include_router(admin_router)
@app.get("/")
def accueil():
    return {
        "message": "Bienvenue sur DevSearch !",
        "status": "operationnel"
    }

@app.get("/health")
def verifier_etat():
    return {
        "status": "ok",
        "application": "DevSearch"
    }

@app.get("/db-health")
def verifier_base_de_donnees():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "devsearch_db"
        }
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Impossible de se connecter Ã  PostgreSQL."
        )
@app.get("/app", include_in_schema=False)
def interface_devsearch():
    return FileResponse(FRONTEND_DIR / "index.html")
BASE_DIR = Path(__file__).resolve().parents[2]

@app.get("/admin", include_in_schema=False)
def page_administration():
    admin_file = BASE_DIR / "frontend" / "admin.html"
    return FileResponse(admin_file)
from backend.app.search.indexer import rebuild_index

@app.on_event("startup")
def reconstruire_index_recherche():
    nombre = rebuild_index()
    print(f"Indexation terminée : {nombre} document(s) indexé(s).")
