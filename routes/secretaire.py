from flask import Blueprint, render_template
from database import db
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from constants import (
    DEMANDE_EN_ATTENTE,
    RDV_ARRIVE,
    RDV_ANNULE,
    RDV_TERMINE
)

secretaire_bp = Blueprint(
    "secretaire",
    __name__,
    url_prefix="/secretaire"
)


@secretaire_bp.route("/")
@secretaire_bp.route("/dashboard")
def dashboard():

    # Date actuelle au Maroc
    maintenant = datetime.now(ZoneInfo("Africa/Casablanca"))

    # Début et fin de la journée
    debut = maintenant.replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    fin = debut + timedelta(days=1)

    filtre_jour = {
        "date_debut": {
            "$gte": debut.astimezone(timezone.utc),
            "$lt": fin.astimezone(timezone.utc)
        }
    }

    # Demandes en attente
    demandes_attente = db.demandes.count_documents({
        "statut": DEMANDE_EN_ATTENTE
    })

    # Rendez-vous du jour
    rdv_jour = db.rendez_vous.count_documents({
        **filtre_jour,
        "statut": {"$ne": RDV_ANNULE}
    })

    # Patients dans la salle d'attente
    patients_arrives = db.rendez_vous.count_documents({
        **filtre_jour,
        "statut": RDV_ARRIVE
    })

    # Consultations terminées
    consultations_jour = db.rendez_vous.count_documents({
        **filtre_jour,
        "statut": RDV_TERMINE
    })

    return render_template(
        "secretaire/dashboard.html",
        demandes_attente=demandes_attente,
        rdv_jour=rdv_jour,
        patients_arrives=patients_arrives,
        consultations_jour=consultations_jour,
        date_jour=maintenant.strftime("%d/%m/%Y")
    )