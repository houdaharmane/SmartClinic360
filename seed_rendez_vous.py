from database import db, client
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict
import random

from models.demande import creer_demande
from models.rendez_vous import creer_rendez_vous

from constants import (
    CRENEAU_LIBRE,
    CRENEAU_RESERVE,
    DEMANDE_CONFIRMEE,
    RDV_CONFIRME,
    RDV_ANNULE,
    PRIORITES
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

NOMBRE_RDV = 40

FUSEAU_MAROC = ZoneInfo("Africa/Casablanca")

maintenant = datetime.now(timezone.utc)

random.seed(42)


# ==========================================
# 2. RECUPERATION DES DONNEES DE TEST
# ==========================================

patients = list(db.patients.aggregate([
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
            "utilisateur.actif": True,
            "utilisateur.email": {
                "$regex": r"^patient[0-9]+@smartclinic\.ma$"
            }
        }
    }
]))


secretaire = db.utilisateurs.find_one({
    "role": "secretaire",
    "actif": True,
    "email": "secretaire1@smartclinic.ma"
})


if not patients or not secretaire:
    raise RuntimeError(
        "Exécutez d'abord seed.py"
    )


# ==========================================
# 3. SUPPRESSION DES ANCIENS RDV DE TEST
# ==========================================

anciens_rdv = list(db.rendez_vous.find({
    "donnee_test": True,
    "statut": RDV_CONFIRME
}))

supprimes = 0

for rdv in anciens_rdv:

    with client.start_session() as session:

        with session.start_transaction():

            # Ne pas supprimer un RDV ayant
            # déjà une consultation

            consultation = db.consultations.find_one(
                {"rendez_vous_id": rdv["_id"]},
                session=session
            )

            if consultation:
                continue

            # Vérifier que la demande est fictive

            demande = db.demandes.find_one(
                {
                    "_id": rdv["demande_id"],
                    "donnee_test": True
                },
                session=session
            )

            if not demande:
                continue

            # Supprimer uniquement le RDV fictif
            # s'il est toujours confirmé

            resultat = db.rendez_vous.delete_one(
                {
                    "_id": rdv["_id"],
                    "donnee_test": True,
                    "statut": RDV_CONFIRME
                },
                session=session
            )

            if resultat.deleted_count != 1:
                continue

            # Supprimer sa demande fictive

            db.demandes.delete_one(
                {
                    "_id": rdv["demande_id"],
                    "donnee_test": True
                },
                session=session
            )

            # Vérifier si le créneau est encore utilisé

            autre_rdv = db.rendez_vous.find_one(
                {
                    "creneau_id": rdv["creneau_id"],
                    "statut": {"$ne": RDV_ANNULE}
                },
                session=session
            )

            autre_demande = db.demandes.find_one(
                {
                    "creneau_id": rdv["creneau_id"],
                    "statut": {
                        "$in": ["EN_ATTENTE", "CONFIRMEE"]
                    }
                },
                session=session
            )

            # Libérer le créneau si possible

            if not autre_rdv and not autre_demande:

                db.creneaux.update_one(
                    {
                        "_id": rdv["creneau_id"],
                        "statut": CRENEAU_RESERVE
                    },
                    {
                        "$set": {
                            "statut": CRENEAU_LIBRE
                        }
                    },
                    session=session
                )

        supprimes += 1

print(f"{supprimes} anciens RDV fictifs supprimés.")


# ==========================================
# 4. RECUPERATION DES CRENEAUX LIBRES
# ==========================================

creneaux = list(db.creneaux.find({
    "statut": CRENEAU_LIBRE,
    "date_debut": {
        "$gt": maintenant
    }
}))


# Convertir une date MongoDB vers UTC

def date_utc(date):

    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)

    return date.astimezone(timezone.utc)


# Convertir une date vers le fuseau marocain

def date_locale(date):

    return date_utc(date).astimezone(FUSEAU_MAROC)


# ==========================================
# 5. REGROUPER LES CRENEAUX PAR JOUR
# ==========================================

creneaux_par_jour = defaultdict(list)

for creneau in creneaux:

    jour = date_locale(
        creneau["date_debut"]
    ).date()

    creneaux_par_jour[jour].append(creneau)


# Sélectionner les 5 prochaines journées
# ayant des créneaux disponibles

jours = sorted(creneaux_par_jour.keys())[:5]

if not jours:
    raise RuntimeError(
        "Aucun créneau libre futur. "
        "Relancez seed.py."
    )


# Répartition du nombre de RDV par jour

quotient, reste = divmod(NOMBRE_RDV, len(jours))

objectifs = {
    jour: quotient + (1 if i < reste else 0)
    for i, jour in enumerate(jours)
}


# ==========================================
# 6. CREATION D'UN RENDEZ-VOUS
# ==========================================

def creer_rdv_test(creneau):

    medecin = db.medecins.find_one({
        "_id": creneau["medecin_id"]
    })

    if not medecin:
        return False

    utilisateur = db.utilisateurs.find_one({
        "_id": medecin["utilisateur_id"],
        "actif": True,
        "email": {
            "$regex": r"^medecin[0-9]+@smartclinic\.ma$"
        }
    })

    specialite = db.specialites.find_one({
        "_id": medecin["specialite_id"]
    })

    if not utilisateur or not specialite:
        return False

    medecin_nom = (
        "Dr. " + utilisateur["prenom"]
        + " " + utilisateur["nom"]
    )

    # Mélanger les patients

    patients_melanges = patients.copy()
    random.shuffle(patients_melanges)

    with client.start_session() as session:

        with session.start_transaction():

            patient_disponible = None

            # Chercher un patient sans conflit horaire

            for patient in patients_melanges:

                conflit = db.rendez_vous.find_one(
                    {
                        "patient_id": patient["_id"],
                        "statut": {"$ne": RDV_ANNULE},
                        "date_debut": {
                            "$lt": creneau["date_fin"]
                        },
                        "date_fin": {
                            "$gt": creneau["date_debut"]
                        }
                    },
                    session=session
                )

                if not conflit:
                    patient_disponible = patient
                    break

            if not patient_disponible:
                return False

            # Vérifier également le médecin

            conflit_medecin = db.rendez_vous.find_one(
                {
                    "medecin_id": medecin["_id"],
                    "statut": {"$ne": RDV_ANNULE},
                    "date_debut": {
                        "$lt": creneau["date_fin"]
                    },
                    "date_fin": {
                        "$gt": creneau["date_debut"]
                    }
                },
                session=session
            )

            if conflit_medecin:
                return False

            # Réserver le créneau

            resultat = db.creneaux.update_one(
                {
                    "_id": creneau["_id"],
                    "statut": CRENEAU_LIBRE
                },
                {
                    "$set": {
                        "statut": CRENEAU_RESERVE
                    }
                },
                session=session
            )

            if resultat.modified_count != 1:
                return False

            # ==================================
            # NOUVEAU : ATTRIBUTION DE LA PRIORITE
            # ==================================

            priorite = random.choice(PRIORITES)

            # Créer la demande avec sa priorité
            # La deadline est calculée automatiquement

            demande = creer_demande(
                patient_disponible["_id"],
                medecin["_id"],
                creneau["_id"],
                "Consultation de test",
                priorite=priorite
            )

            demande["statut"] = DEMANDE_CONFIRMEE

            demande["traitee_par"] = secretaire["_id"]

            demande["date_traitement"] = datetime.now(
                timezone.utc
            )

            demande["donnee_test"] = True

            # Enregistrer la demande dans MongoDB

            demande_id = db.demandes.insert_one(
                demande,
                session=session
            ).inserted_id

            # ==================================
            # CREATION DU RENDEZ-VOUS
            # ==================================

            rdv = creer_rendez_vous(
                demande_id,
                patient_disponible["_id"],
                medecin["_id"],
                creneau["_id"],
                medecin_nom,
                specialite["nom"],
                date_utc(creneau["date_debut"]),
                date_utc(creneau["date_fin"]),

                # Récupérer la priorité de la demande
                priorite=demande["priorite"],

                # Récupérer la deadline de la demande
                deadline=demande["deadline"]
            )

            rdv["donnee_test"] = True

            # Enregistrer le rendez-vous dans MongoDB

            db.rendez_vous.insert_one(
                rdv,
                session=session
            )

    # Afficher les informations du rendez-vous

    print(
        f"RDV créé : "
        f"{date_locale(creneau['date_debut']).strftime('%d/%m/%Y %H:%M')}"
        f" | {medecin_nom}"
        f" | {specialite['nom']}"
    )

    print(
        f"Priorité : {rdv['priorite']}"
    )

    print(
        f"Deadline : "
        f"{date_locale(rdv['deadline']).strftime('%d/%m/%Y %H:%M')}"
    )

    print(
        f"Deadline respectée : "
        f"{rdv['deadline_respectee']}"
    )

    print("--------------------------------")

    return True


# ==========================================
# 7. GENERATION DES RENDEZ-VOUS
# ==========================================

compteur = 0

for jour in jours:

    print(f"\n--- Journée du {jour} ---")

    creneaux_jour = creneaux_par_jour[jour]

    # Regrouper les créneaux par heure

    creneaux_par_heure = defaultdict(list)

    for creneau in creneaux_jour:

        heure = creneau["date_debut"]

        creneaux_par_heure[heure].append(creneau)

    heures = list(creneaux_par_heure.keys())

    random.shuffle(heures)

    for liste in creneaux_par_heure.values():
        random.shuffle(liste)

    compteur_jour = 0

    objectif = objectifs[jour]

    # Premier passage : varier les horaires
    # Deuxième passage : autoriser quelques RDV simultanés

    for passage in range(2):

        for heure in heures:

            if compteur_jour >= objectif:
                break

            liste = creneaux_par_heure[heure]

            while liste:

                creneau = liste.pop()

                if creer_rdv_test(creneau):

                    compteur += 1
                    compteur_jour += 1

                    break

        if compteur_jour >= objectif:
            break

    print(
        f"Total de la journée : "
        f"{compteur_jour}/{objectif}"
    )


# ==========================================
# 8. RESULTAT FINAL
# ==========================================

print("\n================================")
print(f"{compteur} rendez-vous fictifs créés.")
print("================================")

if compteur < NOMBRE_RDV:

    print(
        "Attention : nombre de créneaux "
        "disponibles insuffisant."
    )


# ==========================================
# 9. STATISTIQUES DES PRIORITES
# ==========================================

print("\n===== REPARTITION DES PRIORITES =====")

for priorite in PRIORITES:

    total = db.rendez_vous.count_documents({
        "donnee_test": True,
        "statut": RDV_CONFIRME,
        "priorite": priorite
    })

    print(f"{priorite} : {total}")


# ==========================================
# 10. STATISTIQUES DES DEADLINES
# ==========================================

respectees = db.rendez_vous.count_documents({
    "donnee_test": True,
    "statut": RDV_CONFIRME,
    "deadline_respectee": True
})

non_respectees = db.rendez_vous.count_documents({
    "donnee_test": True,
    "statut": RDV_CONFIRME,
    "deadline_respectee": False
})

print("\n===== STATISTIQUES DES DEADLINES =====")

print(f"Deadlines respectées : {respectees}")

print(f"Deadlines non respectées : {non_respectees}")

print("======================================")
