from constants import RDV_CONFIRME

def creer_rendez_vous(demande_id, patient_id, medecin_id,
                      creneau_id, medecin_nom, specialite_nom,
                      date_debut, date_fin):
    return {
        "priorite": "NORMALE",
        "demande_id": demande_id,
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "creneau_id": creneau_id,
        "medecin_nom": medecin_nom,
        "specialite_nom": specialite_nom,
        "date_debut": date_debut,
        "date_fin": date_fin,
        "statut": RDV_CONFIRME,
        "motif_annulation": None,
        "annule_par": None
        
    }