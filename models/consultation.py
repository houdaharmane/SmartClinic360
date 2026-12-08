from datetime import datetime, timezone

def creer_consultation(rendez_vous_id, patient_id, medecin_id,
                       specialite_id, diagnostic, traitement):
    return {
        "rendez_vous_id": rendez_vous_id,
        "patient_id": patient_id,
        "medecin_id": medecin_id,
        "specialite_id": specialite_id,
        "date_consultation": datetime.now(timezone.utc),
        "diagnostic": diagnostic,
        "traitement": traitement,
        "ordonnance": [],
        "observations": ""
    }