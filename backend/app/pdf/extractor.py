
import pymupdf


def extract_pdf_text(file_path: str) -> str:
    """
    Extrait le texte de toutes les pages d'un PDF.
    """

    extracted_text = []

    with pymupdf.open(file_path) as pdf:
        for page in pdf:
            text = page.get_text("text")

            if text.strip():
                extracted_text.append(text)

    return "\n".join(extracted_text).strip()
