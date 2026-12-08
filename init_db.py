from database import db

collections = [
    "utilisateurs",
    "patients",
    "medecins",
    "specialites",
    "creneaux",
    "demandes",
    "rendez_vous",
    "consultations",
    "notifications"
]

# Récupérer les collections existantes
existantes = db.list_collection_names()

# Créer les collections manquantes
for nom in collections:
    if nom not in existantes:
        db.create_collection(nom)
        print(f"Collection {nom} créée.")
    else:
        print(f"Collection {nom} existe déjà.")

print("\nInitialisation terminée !")