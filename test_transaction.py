from database import client, db
from bson import ObjectId

# Identifiant unique pour le test
test_id = ObjectId()

# Collections temporaires de test
collection1 = db.test_transaction_1
collection2 = db.test_transaction_2

# Création préalable des collections
for nom in ["test_transaction_1", "test_transaction_2"]:
    if nom not in db.list_collection_names():
        db.create_collection(nom)

try:
    with client.start_session() as session:

        with session.start_transaction():

            collection1.insert_one({
                "_id": test_id,
                "message": "Operation 1"
            }, session=session)

            collection2.insert_one({
                "_id": test_id,
                "message": "Operation 2"
            }, session=session)

    # Vérification après validation
    assert collection1.find_one({"_id": test_id})
    assert collection2.find_one({"_id": test_id})

    print("Transaction MongoDB reussie !")
    print("Les deux operations ont ete validees.")

finally:
    # Nettoyage des documents de test
    collection1.delete_one({"_id": test_id})
    collection2.delete_one({"_id": test_id})