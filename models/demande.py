from datetime import datetime, timezone
from constants import DEMANDE_EN_ATTENTE

def creer_demande(patient_id, medecin_id, creneau_id, motif):
    return {
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "creneau_id": creneau_id,
        "motif": motif,
        "statut": DEMANDE_EN_ATTENTE,
        "date_demande": datetime.now(timezone.utc),
        "traitee_par": None,
        "date_traitement": None,
        "motif_refus": None
    }