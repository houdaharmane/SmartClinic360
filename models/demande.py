from datetime import datetime, timezone

from constants import (
    DEMANDE_EN_ATTENTE,
    PRIORITE_NORMALE
)

from services.priorite import (
    calculer_deadline,
    obtenir_ordre_priorite
)


def creer_demande(
    patient_id,
    medecin_id,
    creneau_id,
    motif,
    priorite=PRIORITE_NORMALE
):

    date_demande = datetime.now(timezone.utc)

    deadline = calculer_deadline(
        priorite,
        date_demande
    )

    return {
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "creneau_id": creneau_id,
        "motif": motif,

        # Gestion de la priorité
        "priorite": priorite,

        "ordre_priorite": obtenir_ordre_priorite(
            priorite
        ),

        "deadline": deadline,

        # Informations de la demande
        "statut": DEMANDE_EN_ATTENTE,
        "date_demande": date_demande,
        "traitee_par": None,
        "date_traitement": None,
        "motif_refus": None
    }