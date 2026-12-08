from constants import CRENEAU_LIBRE

def creer_creneau(medecin_id, date_debut, date_fin):
    return {
        "medecin_id": medecin_id,
        "date_debut": date_debut,
        "date_fin": date_fin,
        "statut": CRENEAU_LIBRE
    }