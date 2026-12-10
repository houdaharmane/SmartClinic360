from database import db
from bson import json_util

backup = {}

# Récupérer toutes les collections
collections = db.list_collection_names()

print("Base de données :", db.name)

for collection in collections:

    documents = list(db[collection].find())

    backup[collection] = documents

    print(
        f"{collection} : "
        f"{len(documents)} documents exportés"
    )

# Enregistrer les données au format Extended JSON
with open(
    "smartclinic_backup.json",
    "w",
    encoding="utf-8"
) as fichier:

    fichier.write(
        json_util.dumps(
            backup,
            indent=4,
            json_options=json_util.CANONICAL_JSON_OPTIONS
        )
    )

print("\nExportation terminée avec succès !")
print("Fichier : smartclinic_backup.json")