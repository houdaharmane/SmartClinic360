from database import db
from bson import json_util
from pymongo import ReplaceOne

with open(
    "smartclinic_backup.json",
    "r",
    encoding="utf-8"
) as fichier:

    backup = json_util.loads(fichier.read())

print("Base de destination :", db.name)

confirmation = input(
    "Confirmer l'importation ? (oui/non) : "
)

if confirmation.lower() != "oui":
    print("Importation annulée.")
    exit()

for collection, documents in backup.items():

    if documents:

        operations = [
            ReplaceOne(
                {"_id": document["_id"]},
                document,
                upsert=True
            )
            for document in documents
        ]

        db[collection].bulk_write(operations)

    print(
        f"{collection} : "
        f"{len(documents)} documents importés"
    )

print("\nImportation terminée avec succès !")