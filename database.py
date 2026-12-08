from pymongo import MongoClient
from config import Config

client = MongoClient(
    Config.MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[Config.DB_NAME]

if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("Connexion MongoDB réussie !")
        print("Base de données :", db.name)
    except Exception as e:
        print("Erreur de connexion :", e)