
import os
from dotenv import load_dotenv

# Charger les variables depuis le fichier .env
load_dotenv()


class Config:

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI")
    DB_NAME = os.getenv("DB_NAME")

    # Flask security
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Session cookies
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Secure cookie: False en développement local HTTP
    # True en production avec HTTPS
    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Vérification des variables obligatoires
    if not MONGO_URI:
        raise RuntimeError("MONGO_URI est manquant dans le fichier .env")

    if not DB_NAME:
        raise RuntimeError("DB_NAME est manquant dans le fichier .env")

    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY est manquant dans le fichier .env")
