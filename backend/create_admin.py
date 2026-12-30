
from getpass import getpass

from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.security.auth import hash_password


def create_admin():
    db = SessionLocal()

    try:
        username = input("Nom d'utilisateur administrateur : ").strip()
        email = input("Adresse email : ").strip()
        password = getpass("Mot de passe : ")
        confirmation = getpass("Confirmer le mot de passe : ")

        if not username or not email or not password:
            print("Tous les champs sont obligatoires.")
            return

        if password != confirmation:
            print("Les mots de passe ne correspondent pas.")
            return

        if db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first():
            print("Cet utilisateur existe déjà.")
            return

        admin = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Compte administrateur créé avec succès.")

    except Exception as error:
        db.rollback()
        print("Erreur lors de la création :", error)

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
