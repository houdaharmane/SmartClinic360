from flask import Blueprint, render_template, jsonify, request
from bson import ObjectId
import re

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


# ==========================================
# 1. DASHBOARD SECRETAIRE
# ==========================================

@secretaire_bp.route("/")
@secretaire_bp.route("/dashboard")
def dashboard():

    # Date actuelle au Maroc
    maintenant = datetime.now(
        ZoneInfo("Africa/Casablanca")
    )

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

    # Affichage du dashboard
    return render_template(
        "secretaire/dashboard.html",
        demandes_attente=demandes_attente,
        rdv_jour=rdv_jour,
        patients_arrives=patients_arrives,
        consultations_jour=consultations_jour,
        date_jour=maintenant.strftime("%d/%m/%Y")
    )


# ==========================================
# 2. CALENDRIER DES RENDEZ-VOUS
# ==========================================

@secretaire_bp.route("/rendez-vous")
def rendez_vous():

    # Récupération des médecins actifs
    medecins = list(db.medecins.aggregate([

        {
            "$lookup": {
                "from": "utilisateurs",
                "localField": "utilisateur_id",
                "foreignField": "_id",
                "as": "utilisateur"
            }
        },

        {"$unwind": "$utilisateur"},

        {
            "$match": {
                "utilisateur.actif": True
            }
        },

        {
            "$lookup": {
                "from": "specialites",
                "localField": "specialite_id",
                "foreignField": "_id",
                "as": "specialite"
            }
        },

        {"$unwind": "$specialite"},

        {
            "$project": {
                "_id": 1,
                "nom": "$utilisateur.nom",
                "prenom": "$utilisateur.prenom",
                "specialite": "$specialite.nom",
                "bureau": 1
            }
        },

        {"$sort": {"nom": 1, "prenom": 1}}

    ]))

    # Récupération des spécialités pour le filtre
    specialites = list(
        db.specialites.find().sort("nom", 1)
    )

    # Affichage du calendrier
    return render_template(
        "secretaire/rendez_vous.html",
        medecins=medecins,
        specialites=specialites
    )

# ==========================================
# 3. API DES RENDEZ-VOUS
# ==========================================

@secretaire_bp.route("/api/rendez-vous")
def api_rendez_vous():

    # Récupération des filtres
    medecin_id = request.args.get("medecin", "")
    specialite = request.args.get("specialite", "")
    statut = request.args.get("statut", "")
    recherche = request.args.get("recherche", "").strip()

    debut = request.args.get("start")
    fin = request.args.get("end")

    filtre = {}

    # Filtrer par période du calendrier
    try:
        if debut and fin:
            date_debut = datetime.fromisoformat(
                debut.replace("Z", "+00:00")
            )

            date_fin = datetime.fromisoformat(
                fin.replace("Z", "+00:00")
            )

            filtre["date_debut"] = {
                "$lt": date_fin
            }

            filtre["date_fin"] = {
                "$gt": date_debut
            }

    except ValueError:
        return jsonify({"erreur": "Date invalide"}), 400

    # Filtrer par médecin
    if medecin_id:
        if not ObjectId.is_valid(medecin_id):
            return jsonify({"erreur": "Médecin invalide"}), 400

        filtre["medecin_id"] = ObjectId(medecin_id)

    # Filtrer par spécialité
    if specialite:
        filtre["specialite_nom"] = specialite

    # Filtrer par statut
    if statut:
        filtre["statut"] = statut

    # Agrégation MongoDB
    pipeline = [

        {"$match": filtre},

        {
            "$lookup": {
                "from": "patients",
                "localField": "patient_id",
                "foreignField": "_id",
                "as": "patient"
            }
        },

        {"$unwind": "$patient"},

        {
            "$lookup": {
                "from": "utilisateurs",
                "localField": "patient.utilisateur_id",
                "foreignField": "_id",
                "as": "utilisateur"
            }
        },

        {"$unwind": "$utilisateur"},

        {
            "$addFields": {
                "patient_nom": {
                    "$concat": [
                        "$utilisateur.prenom",
                        " ",
                        "$utilisateur.nom"
                    ]
                }
            }
        }
    ]

    # Rechercher un patient par son nom
    if recherche:
        pipeline.append({
            "$match": {
                "patient_nom": {
                    "$regex": re.escape(recherche),
                    "$options": "i"
                }
            }
        })

    # Exécuter l'agrégation
    rendez_vous = list(
        db.rendez_vous.aggregate(pipeline)
    )

    # Couleurs des spécialités
    couleurs = {
        "cardiologie": ("#edf3ff", "#2563eb"),
        "dermatologie": ("#f2ecff", "#805ad5"),
        "pediatrie": ("#e7f8f1", "#15966c"),
        "pédiatrie": ("#e7f8f1", "#15966c"),
        "neurologie": ("#fff3e3", "#d97706"),
        "medecine generale": ("#fcecef", "#be5674"),
        "médecine générale": ("#fcecef", "#be5674")
    }

    events = []

    for rdv in rendez_vous:

        specialite_nom = rdv.get("specialite_nom", "")

        fond, texte = couleurs.get(
            specialite_nom.lower(),
            ("#edf0f5", "#64748b")
        )

        if rdv["statut"] == "ANNULE":
            fond, texte = "#f1f2f4", "#64748b"

        events.append({

            "id": str(rdv["_id"]),

            "title": rdv["patient_nom"],

            "start": rdv["date_debut"].replace(
                tzinfo=timezone.utc
            ).isoformat(),

            "end": rdv["date_fin"].replace(
                tzinfo=timezone.utc
            ).isoformat(),

            "backgroundColor": fond,

            "borderColor": texte,

            "textColor": texte,

            "extendedProps": {
                "patient": rdv["patient_nom"],
                "medecin": rdv.get("medecin_nom", ""),
                "specialite": specialite_nom,
                "statut": rdv["statut"]
            }

        })

    return jsonify(events)
