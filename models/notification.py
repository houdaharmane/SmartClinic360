from datetime import datetime, timezone

def creer_notification(utilisateur_id, titre, message):
    return {
        "utilisateur_id": utilisateur_id,
        "titre": titre,
        "message": message,
        "lu": False,
        "date_creation": datetime.now(timezone.utc)
    }