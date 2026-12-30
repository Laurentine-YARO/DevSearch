
from backend.app.database.connection import SessionLocal
from backend.app.models.source import Source


SOURCES = [
    {
        "name": "Documentation officielle Python",
        "url": "https://docs.python.org/3/",
        "description": "Documentation du langage Python."
    },
    {
        "name": "MDN Web Docs",
        "url": "https://developer.mozilla.org/",
        "description": "Documentation des technologies web : HTML, CSS et JavaScript."
    },
    {
        "name": "Documentation Laravel",
        "url": "https://laravel.com/docs",
        "description": "Documentation du framework PHP Laravel."
    },
    {
        "name": "Documentation Flutter",
        "url": "https://docs.flutter.dev/",
        "description": "Documentation du framework Flutter."
    },
    {
        "name": "Documentation PostgreSQL",
        "url": "https://www.postgresql.org/docs/",
        "description": "Documentation du système de gestion de bases de données PostgreSQL."
    },
    {
        "name": "Documentation Django",
        "url": "https://docs.djangoproject.com/",
        "description": "Documentation du framework web Django."
    },
    {
        "name": "Documentation FastAPI",
        "url": "https://fastapi.tiangolo.com/",
        "description": "Documentation du framework Python FastAPI."
    },
    {
        "name": "Documentation Git",
        "url": "https://git-scm.com/doc",
        "description": "Documentation du système de gestion de versions Git."
    }
]


def seed_sources():
    db = SessionLocal()

    try:
        for source_data in SOURCES:
            existing = db.query(Source).filter_by(
                url=source_data["url"]
            ).first()

            if existing is None:
                source = Source(**source_data)
                db.add(source)

        db.commit()

        print("Initialisation des sources terminee avec succes !")
        print(f"Sources prevues : {len(SOURCES)}")

    except Exception as error:
        db.rollback()
        print("Erreur pendant l'initialisation :", error)

    finally:
        db.close()


if __name__ == "__main__":
    seed_sources()
