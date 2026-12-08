from datetime import datetime, timezone
from werkzeug.security import generate_password_hash

def creer_utilisateur(nom, prenom, email, password, role, telephone=""):
    return {
        "nom": nom,
        "prenom": prenom,
        "email": email.strip().lower(),
        "password_hash": generate_password_hash(password),
        "role": role,
        "telephone": telephone,
        "actif": True,
        "date_creation": datetime.now(timezone.utc)
    }