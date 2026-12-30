
from backend.app.database.connection import SessionLocal
from backend.app.models.category import Category
from backend.app.models.technology import Technology


# Categories principales de DevSearch
CATEGORIES = [
    ("Langages de programmation", "Ressources sur les langages de programmation."),
    ("Développement web", "Technologies et frameworks du développement web."),
    ("Développement mobile", "Technologies de développement d'applications mobiles."),
    ("Bases de données", "Systèmes de gestion et manipulation des données."),
    ("Intelligence artificielle", "IA, apprentissage automatique et science des données."),
    ("Cybersécurité", "Sécurité informatique et protection des systèmes."),
    ("Réseaux et systèmes", "Réseaux informatiques, administration et systèmes."),
    ("Génie logiciel", "Méthodes, outils et bonnes pratiques du génie logiciel.")
]


# Technologies principales
TECHNOLOGIES = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "PHP",
    "Dart",
    "C",
    "C++",
    "C#",
    "Go",
    "Rust",
    "HTML",
    "CSS",
    "React",
    "Vue.js",
    "Angular",
    "FastAPI",
    "Django",
    "Flask",
    "Laravel",
    "Flutter",
    "React Native",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "SQLite",
    "TensorFlow",
    "PyTorch",
    "Scikit-learn",
    "Linux",
    "Docker",
    "Git"
]


def seed_database():
    db = SessionLocal()

    try:
        # Insertion des catégories sans doublons
        for name, description in CATEGORIES:
            existing = db.query(Category).filter_by(name=name).first()

            if existing is None:
                db.add(Category(name=name, description=description))

        # Insertion des technologies sans doublons
        for name in TECHNOLOGIES:
            existing = db.query(Technology).filter_by(name=name).first()

            if existing is None:
                db.add(Technology(name=name))

        db.commit()

        print("Initialisation des donnees terminee avec succes !")
        print(f"Categories prevues : {len(CATEGORIES)}")
        print(f"Technologies prevues : {len(TECHNOLOGIES)}")

    except Exception as error:
        db.rollback()
        print("Erreur pendant l'initialisation :", error)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
