from constants import (
    RDV_CONFIRME,
    PRIORITE_NORMALE
)

from services.priorite import (
    obtenir_ordre_priorite,
    verifier_deadline
)


def creer_rendez_vous(
    demande_id,
    patient_id,
    medecin_id,
    creneau_id,
    medecin_nom,
    specialite_nom,
    date_debut,
    date_fin,
    priorite=PRIORITE_NORMALE,
    deadline=None
):

    return {
        "demande_id": demande_id,
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "creneau_id": creneau_id,
        "medecin_nom": medecin_nom,
        "specialite_nom": specialite_nom,

        "date_debut": date_debut,
        "date_fin": date_fin,

        # Gestion de la priorité
        "priorite": priorite,

        "ordre_priorite": obtenir_ordre_priorite(
            priorite
        ),

        "deadline": deadline,

        "deadline_respectee": (
            verifier_deadline(date_debut, deadline)
            if deadline is not None
            else None
        ),

        # Statut du rendez-vous
        "statut": RDV_CONFIRME,
        "motif_annulation": None,
        "annule_par": None
    }