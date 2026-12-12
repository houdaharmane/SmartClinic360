
from flask import Blueprint, render_template, request, redirect, url_for
from database import db
from models.utilisateur import creer_utilisateur
from datetime import datetime, timezone
from math import ceil
from bson import ObjectId
from werkzeug.security import generate_password_hash
import re


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ==========================================
# OUTILS : NETTOYAGE DES DONNEES
# ==========================================

CHAMPS_SENSIBLES = {
    "password",
    "password_hash",
    "mot_de_passe",
    "secret_key",
    "token",
    "access_token",
    "refresh_token",
    "reset_token"
}


def nettoyer_donnees(donnees):

    if isinstance(donnees, dict):
        resultat = {}

        for cle, valeur in donnees.items():

            if cle.lower() in CHAMPS_SENSIBLES:
                continue

            resultat[cle] = nettoyer_donnees(valeur)

        return resultat

    if isinstance(donnees, list):
        return [nettoyer_donnees(element) for element in donnees]

    if isinstance(donnees, ObjectId):
        return str(donnees)

    if isinstance(donnees, datetime):
        return donnees.strftime("%d/%m/%Y %H:%M:%S")

    return donnees


# ==========================================
# PAGE 1 : TABLEAU DE BORD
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
            utilisateur["date_affichage"] = date_creation.strftime("%d/%m/%Y")
        else:
            utilisateur["date_affichage"] = "Non disponible"

    maintenant = datetime.now(timezone.utc)

    mois_labels = []
    rendez_vous_par_mois = []

    noms_mois = [
        "Janvier", "Février", "Mars", "Avril",
        "Mai", "Juin", "Juillet", "Août",
        "Septembre", "Octobre", "Novembre", "Décembre"
    ]

    for decalage in range(5, -1, -1):

        mois = maintenant.month - decalage
        annee = maintenant.year

        while mois <= 0:
            mois += 12
            annee -= 1

        debut = datetime(annee, mois, 1, tzinfo=timezone.utc)

        if mois == 12:
            fin = datetime(annee + 1, 1, 1, tzinfo=timezone.utc)
        else:
            fin = datetime(annee, mois + 1, 1, tzinfo=timezone.utc)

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
            {"$sort": {"total": -1}}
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
            {"statut": 1, "date_demande": 1}
        ).sort("date_demande", -1).limit(5)
    )

    activites = []

    for demande in demandes_recentes:

        date_demande = demande.get("date_demande")

        if isinstance(date_demande, datetime):
            date_affichage = date_demande.strftime("%d/%m/%Y %H:%M")
        else:
            date_affichage = "Date inconnue"

        activites.append({
            "titre": "Demande de rendez-vous",
            "description": demande.get("statut", "Nouvelle demande"),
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

    recherche = request.args.get("recherche", "").strip()
    role = request.args.get("role", "").strip()
    statut = request.args.get("statut", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
    except (ValueError, TypeError):
        page = 1

    utilisateurs_par_page = 5
    filtre = {}

    if recherche:

        recherche_regex = re.escape(recherche)

        filtre["$or"] = [
            {"nom": {"$regex": recherche_regex, "$options": "i"}},
            {"prenom": {"$regex": recherche_regex, "$options": "i"}},
            {"email": {"$regex": recherche_regex, "$options": "i"}},
            {"telephone": {"$regex": recherche_regex, "$options": "i"}}
        ]

    roles_valides = ["patient", "medecin", "secretaire", "admin"]

    if role in roles_valides:
        filtre["role"] = role

    if statut == "actif":
        filtre["actif"] = True
    elif statut == "inactif":
        filtre["actif"] = False

    total_utilisateurs = db.utilisateurs.count_documents(filtre)

    total_pages = max(
        1,
        ceil(total_utilisateurs / utilisateurs_par_page)
    )

    if page > total_pages:
        page = total_pages

    debut = (page - 1) * utilisateurs_par_page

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
        .limit(utilisateurs_par_page)
    )

    for utilisateur in liste_utilisateurs:

        date_creation = utilisateur.get("date_creation")

        if isinstance(date_creation, datetime):
            utilisateur["date_affichage"] = date_creation.strftime("%d/%m/%Y")
        else:
            utilisateur["date_affichage"] = "Non disponible"

        utilisateur["nom_complet"] = (
            f"{utilisateur.get('prenom', '')} "
            f"{utilisateur.get('nom', '')}"
        ).strip()

    total_tous = db.utilisateurs.count_documents({})
    total_medecins = db.utilisateurs.count_documents({"role": "medecin"})
    total_secretaires = db.utilisateurs.count_documents({"role": "secretaire"})
    total_patients = db.utilisateurs.count_documents({"role": "patient"})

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
        fin_affichage=min(
            debut + utilisateurs_par_page,
            total_utilisateurs
        )
    )


# ==========================================
# PAGE 3 : AJOUTER UN UTILISATEUR
# ==========================================

@admin_bp.route("/utilisateurs/ajouter", methods=["GET", "POST"])
def ajouter_utilisateur():

    erreur = None

    if request.method == "POST":

        nom = request.form.get("nom", "").strip()
        prenom = request.form.get("prenom", "").strip()
        email = request.form.get("email", "").strip().lower()
        telephone = request.form.get("telephone", "").strip()
        mot_de_passe = request.form.get("password", "")
        role = request.form.get("role", "").strip().lower()

        roles_valides = ["patient", "medecin", "secretaire", "admin"]

        if not nom or not prenom or not email or not mot_de_passe or not role:
            erreur = "Veuillez remplir tous les champs obligatoires."

        elif role not in roles_valides:
            erreur = "Le rôle sélectionné est invalide."

        elif len(mot_de_passe) < 8:
            erreur = "Le mot de passe doit contenir au moins 8 caractères."

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            erreur = "Veuillez saisir une adresse email valide."

        elif db.utilisateurs.find_one({"email": email}):
            erreur = "Cette adresse email existe déjà."

        else:

            nouvel_utilisateur = creer_utilisateur(
                nom=nom,
                prenom=prenom,
                email=email,
                password=mot_de_passe,
                role=role,
                telephone=telephone
            )

            db.utilisateurs.insert_one(nouvel_utilisateur)

            return redirect(url_for("admin.utilisateurs"))

    return render_template(
        "admin/ajouter_utilisateur.html",
        erreur=erreur
    )


# ==========================================
# PAGE 4 : MODIFIER UN UTILISATEUR
# ==========================================

@admin_bp.route("/utilisateurs/modifier/<user_id>", methods=["GET", "POST"])
def modifier_utilisateur(user_id):

    erreur = None

    try:
        utilisateur = db.utilisateurs.find_one({
            "_id": ObjectId(user_id)
        })
    except Exception:
        return redirect(url_for("admin.utilisateurs"))

    if utilisateur is None:
        return redirect(url_for("admin.utilisateurs"))

    if request.method == "POST":

        nom = request.form.get("nom", "").strip()
        prenom = request.form.get("prenom", "").strip()
        email = request.form.get("email", "").strip().lower()
        telephone = request.form.get("telephone", "").strip()
        role = request.form.get("role", "").strip().lower()
        mot_de_passe = request.form.get("password", "")

        roles_valides = ["patient", "medecin", "secretaire", "admin"]

        if not nom or not prenom or not email or not role:
            erreur = "Veuillez remplir les champs obligatoires."

        elif role not in roles_valides:
            erreur = "Le rôle sélectionné est invalide."

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            erreur = "Adresse email invalide."

        elif db.utilisateurs.find_one({
            "email": email,
            "_id": {"$ne": utilisateur["_id"]}
        }):
            erreur = "Cette adresse email est déjà utilisée."

        elif mot_de_passe and len(mot_de_passe) < 8:
            erreur = "Le mot de passe doit contenir au moins 8 caractères."

        else:

            modifications = {
                "nom": nom,
                "prenom": prenom,
                "email": email,
                "telephone": telephone,
                "role": role
            }

            if mot_de_passe:
                modifications["password_hash"] = generate_password_hash(
                    mot_de_passe
                )

            db.utilisateurs.update_one(
                {"_id": utilisateur["_id"]},
                {"$set": modifications}
            )

            return redirect(url_for("admin.utilisateurs"))

    return render_template(
        "admin/modifier_utilisateur.html",
        utilisateur=utilisateur,
        erreur=erreur
    )


# ==========================================
# PAGE 5 : ACTIVER OU DESACTIVER UN UTILISATEUR
# ==========================================

@admin_bp.route("/utilisateurs/changer-statut/<user_id>", methods=["POST"])
def changer_statut_utilisateur(user_id):

    try:

        identifiant = ObjectId(user_id)

        utilisateur = db.utilisateurs.find_one({
            "_id": identifiant
        })

        if utilisateur is None:
            return redirect(url_for("admin.utilisateurs"))

        statut_actuel = utilisateur.get("actif", True)
        nouveau_statut = not statut_actuel

        db.utilisateurs.update_one(
            {"_id": identifiant},
            {
                "$set": {
                    "actif": nouveau_statut
                }
            }
        )

        return redirect(url_for("admin.utilisateurs"))

    except Exception as erreur:
        print("Erreur lors du changement de statut :", erreur)
        return redirect(url_for("admin.utilisateurs"))


# ==========================================
# PAGE 6 : SUPPRIMER UN UTILISATEUR
# ==========================================

@admin_bp.route("/utilisateurs/supprimer/<user_id>", methods=["POST"])
def supprimer_utilisateur(user_id):

    try:

        identifiant = ObjectId(user_id)

        utilisateur = db.utilisateurs.find_one({
            "_id": identifiant
        })

        if utilisateur is None:
            return redirect(url_for("admin.utilisateurs"))

        db.utilisateurs.delete_one({
            "_id": identifiant
        })

        return redirect(url_for("admin.utilisateurs"))

    except Exception as erreur:
        print("Erreur lors de la suppression :", erreur)
        return redirect(url_for("admin.utilisateurs"))


# ==========================================
# PAGE 7 : DETAILS D'UN UTILISATEUR
# ==========================================

@admin_bp.route("/utilisateurs/details/<user_id>")
def details_utilisateur(user_id):

    try:

        # Recuperer le compte utilisateur
        utilisateur_brut = db.utilisateurs.find_one({
            "_id": ObjectId(user_id)
        })

        if utilisateur_brut is None:
            return redirect(url_for("admin.utilisateurs"))

        role = utilisateur_brut.get("role")

        # Recuperer les informations selon le role
        donnees_role = {}

        if role == "patient":

            donnees_role = db.patients.find_one({
                "utilisateur_id": utilisateur_brut["_id"]
            }) or {}

        elif role == "medecin":

            donnees_role = db.medecins.find_one({
                "utilisateur_id": utilisateur_brut["_id"]
            }) or {}

            # Recuperer le nom de la specialite
            identifiant_specialite = donnees_role.get("specialite_id")

            if identifiant_specialite:

                specialite = db.specialites.find_one({
                    "_id": identifiant_specialite
                })

                donnees_role["specialite_nom"] = (
                    specialite.get("nom", "Non renseignee")
                    if specialite else "Non renseignee"
                )

        # Nettoyer les informations avant affichage
        utilisateur = nettoyer_donnees(utilisateur_brut)
        donnees_role = nettoyer_donnees(donnees_role)

        # Supprimer l'identifiant technique de l'affichage
        donnees_role.pop("utilisateur_id", None)

        return render_template(
            "admin/details_utilisateur.html",
            utilisateur=utilisateur,
            donnees_role=donnees_role,
            role=role
        )

    except Exception as erreur:

        print("Erreur lors de l'affichage des details :", erreur)

        return redirect(url_for("admin.utilisateurs"))
