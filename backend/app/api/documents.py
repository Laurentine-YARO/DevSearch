
import uuid
from pathlib import Path

from fastapi import UploadFile, File, Form
from backend.app.pdf.extractor import extract_pdf_text
from backend.app.search.indexer import index_document


from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.document import Document
from backend.app.models.category import Category
from backend.app.models.technology import Technology
from backend.app.models.source import Source
from backend.app.schemas.document import DocumentCreate, DocumentResponse
from backend.app.search.indexer import index_document, rebuild_index
from backend.app.security.dependencies import get_current_admin
router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/", response_model=DocumentResponse, status_code=201)
def create_document(data: DocumentCreate, db: Session = Depends(get_db)):
    # Vérifier si l'URL existe déjà
    existing = db.query(Document).filter_by(url=str(data.url)).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Ce document existe déjà."
        )

    # Vérifier la source
    if data.source_id is not None:
        source = db.get(Source, data.source_id)
        if source is None:
            raise HTTPException(status_code=404, detail="Source introuvable.")

    # Vérifier les catégories
    categories = db.query(Category).filter(
        Category.id.in_(data.category_ids)
    ).all()

    if len(categories) != len(set(data.category_ids)):
        raise HTTPException(status_code=404, detail="Une catégorie est introuvable.")

    # Vérifier les technologies
    technologies = db.query(Technology).filter(
        Technology.id.in_(data.technology_ids)
    ).all()

    if len(technologies) != len(set(data.technology_ids)):
        raise HTTPException(status_code=404, detail="Une technologie est introuvable.")

    document = Document(
        title=data.title,
        url=str(data.url),
        content=data.content,
        language=data.language,
        document_type=data.document_type,
        source_id=data.source_id,
        categories=categories,
        technologies=technologies
    )

    db.add(document)
    db.commit()
    db.refresh(document)
    index_document(document)

    return document


@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).order_by(Document.id.desc()).all()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(status_code=404, detail="Document introuvable.")

    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(status_code=404, detail="Document introuvable.")

    db.delete(document)
    db.commit()
    rebuild_index()

@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=201,
    dependencies=[Depends(get_current_admin)]
)

@router.delete(
    "/{document_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)]
)

@router.delete(
    "/{document_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)]
)

@router.post("/upload", status_code=201)
async def upload_pdf(
    file: UploadFile = File(...),
    language: str = Form("fr"),
    title: str | None = Form(None),
    db: Session = Depends(get_db)
):
    """
    Importe un PDF, extrait son texte et l'indexe.
    """

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Veuillez importer un fichier PDF."
        )

    content_bytes = await file.read()

    if len(content_bytes) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Le fichier PDF ne doit pas dépasser 20 Mo."
        )

    if not content_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Le fichier transmis n'est pas un PDF valide."
        )

    storage_dir = Path("data/documents")
    storage_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.pdf"
    file_path = storage_dir / filename

    try:
        with open(file_path, "wb") as pdf_file:
            pdf_file.write(content_bytes)

        extracted_text = extract_pdf_text(str(file_path))

        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail="Aucun texte exploitable trouvé dans ce PDF. "
                       "Il peut s'agir d'un document numérisé."
            )

        document = Document(
            title=title or Path(file.filename).stem,
            url=f"/files/{filename}",
            content=extracted_text,
            language=language,
            document_type="pdf"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        index_document(document)

        return {
            "message": "PDF importé et indexé avec succès.",
            "document_id": document.id,
            "title": document.title,
            "filename": file.filename,
            "pages_text_length": len(extracted_text),
            "document_type": "pdf"
        }

    except HTTPException:
        if file_path.exists():
            file_path.unlink()
        raise

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Une erreur est survenue lors de l'importation du PDF."
        )

    finally:
        await file.close()
