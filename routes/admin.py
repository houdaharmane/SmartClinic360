
from flask import Blueprint, render_template, request
from database import db

from datetime import datetime, timezone
from math import ceil
import re


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# ==========================================
# PAGE 1 : DASHBOARD
# ==========================================

@admin_bp.route("/dashboard")
def dashboard():

    total_patients = db.patients.count_documents({})
    total_medecins = db.medecins.count_documents({})
    total_rendez_vous = db.rendez_vous.count_documents({})
    total_specialites = db.specialites.count_documents({})

    derniers_utilisateurs = list(
        db.utilisateurs.find(
            {},
            {
                "nom": 1,
                "prenom": 1,
                "role": 1,
                "actif": 1,
                "date_creation": 1
            }
        ).sort("date_creation", -1).limit(5)
    )

    for utilisateur in derniers_utilisateurs:

        date_creation = utilisateur.get("date_creation")

        if isinstance(date_creation, datetime):
            utilisateur["date_affichage"] = date_creation.strftime(
                "%d/%m/%Y"
            )
        else:
            utilisateur["date_affichage"] = "Non disponible"

    maintenant = datetime.now(timezone.utc)

    mois_labels = []
    rendez_vous_par_mois = []

    noms_mois = [
        "Janvier", "Février", "Mars",
        "Avril", "Mai", "Juin",
        "Juillet", "Août", "Septembre",
        "Octobre", "Novembre", "Décembre"
    ]

    for decalage in range(5, -1, -1):

        mois = maintenant.month - decalage
        annee = maintenant.year

        while mois <= 0:
            mois += 12
            annee -= 1

        debut = datetime(
            annee, mois, 1,
            tzinfo=timezone.utc
        )

        if mois == 12:
            fin = datetime(
                annee + 1, 1, 1,
                tzinfo=timezone.utc
            )
        else:
            fin = datetime(
                annee, mois + 1, 1,
                tzinfo=timezone.utc
            )

        nombre = db.rendez_vous.count_documents({
            "date_debut": {
                "$gte": debut,
                "$lt": fin
            }
        })

        mois_labels.append(noms_mois[mois - 1])
        rendez_vous_par_mois.append(nombre)

    resultat_services = list(
        db.rendez_vous.aggregate([
            {
                "$group": {
                    "_id": "$specialite_nom",
                    "total": {"$sum": 1}
                }
            },
            {
                "$sort": {"total": -1}
            }
        ])
    )

    services_labels = [
        service["_id"] or "Non spécifié"
        for service in resultat_services
    ]

    services_data = [
        service["total"]
        for service in resultat_services
    ]

    demandes_recentes = list(
        db.demandes.find(
            {},
            {
                "statut": 1,
                "date_demande": 1
            }
        ).sort("date_demande", -1).limit(5)
    )

    activites = []

    for demande in demandes_recentes:

        date_demande = demande.get("date_demande")

        if isinstance(date_demande, datetime):
            date_affichage = date_demande.strftime(
                "%d/%m/%Y %H:%M"
            )
        else:
            date_affichage = "Date inconnue"

        activites.append({
            "titre": "Demande de rendez-vous",
            "description": demande.get(
                "statut",
                "Nouvelle demande"
            ),
            "date": date_affichage
        })

    return render_template(
        "admin/dashboard.html",

        total_patients=total_patients,
        total_medecins=total_medecins,
        total_rendez_vous=total_rendez_vous,
        total_specialites=total_specialites,

        derniers_utilisateurs=derniers_utilisateurs,

        mois_labels=mois_labels,
        rendez_vous_par_mois=rendez_vous_par_mois,

        services_labels=services_labels,
        services_data=services_data,

        activites=activites
    )


# ==========================================
# PAGE 2 : GESTION DES UTILISATEURS
# ==========================================

@admin_bp.route("/utilisateurs")
def utilisateurs():

    # Recherche
    recherche = request.args.get("recherche", "").strip()

    # Filtre par rôle
    role = request.args.get("role", "").strip()

    # Filtre par statut
    statut = request.args.get("statut", "").strip()

    # Pagination
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1

    par_page = 5

    # Construction du filtre MongoDB
    filtre = {}

    if recherche:
        recherche_regex = re.escape(recherche)

        filtre["$or"] = [
            {"nom": {"$regex": recherche_regex, "$options": "i"}},
            {"prenom": {"$regex": recherche_regex, "$options": "i"}},
            {"email": {"$regex": recherche_regex, "$options": "i"}},
            {"telephone": {"$regex": recherche_regex, "$options": "i"}}
        ]

    roles_valides = [
        "patient",
        "medecin",
        "secretaire",
        "admin"
    ]

    if role in roles_valides:
        filtre["role"] = role

    if statut == "actif":
        filtre["actif"] = True
    elif statut == "inactif":
        filtre["actif"] = False

    # Nombre total après filtrage
    total_utilisateurs = db.utilisateurs.count_documents(filtre)

    total_pages = max(1, ceil(total_utilisateurs / par_page))

    if page > total_pages:
        page = total_pages

    debut = (page - 1) * par_page

    # Récupération des utilisateurs
    liste_utilisateurs = list(
        db.utilisateurs.find(
            filtre,
            {
                "nom": 1,
                "prenom": 1,
                "email": 1,
                "telephone": 1,
                "role": 1,
                "actif": 1,
                "date_creation": 1
            }
        )
        .sort("date_creation", -1)
        .skip(debut)
        .limit(par_page)
    )

    # Formatage des dates
    for utilisateur in liste_utilisateurs:

        date_creation = utilisateur.get("date_creation")

        if isinstance(date_creation, datetime):
            utilisateur["date_affichage"] = date_creation.strftime(
                "%d/%m/%Y"
            )
        else:
            utilisateur["date_affichage"] = "Non disponible"

        utilisateur["nom_complet"] = (
            f"{utilisateur.get('prenom', '')} "
            f"{utilisateur.get('nom', '')}"
        ).strip()

    # Compteurs par rôle
    total_tous = db.utilisateurs.count_documents({})

    total_medecins = db.utilisateurs.count_documents({
        "role": "medecin"
    })

    total_secretaires = db.utilisateurs.count_documents({
        "role": "secretaire"
    })

    total_patients = db.utilisateurs.count_documents({
        "role": "patient"
    })

    # Pagination : numéros des pages
    numeros_pages = range(1, total_pages + 1)

    return render_template(
        "admin/utilisateurs.html",

        utilisateurs=liste_utilisateurs,

        total_utilisateurs=total_utilisateurs,
        total_tous=total_tous,
        total_medecins=total_medecins,
        total_secretaires=total_secretaires,
        total_patients=total_patients,

        recherche=recherche,
        role_selectionne=role,
        statut_selectionne=statut,

        page=page,
        total_pages=total_pages,
        numeros_pages=numeros_pages,

        debut_affichage=debut + 1 if total_utilisateurs else 0,
        fin_affichage=min(debut + par_page, total_utilisateurs)
    )
