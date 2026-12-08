from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from database import db

from models.utilisateur import creer_utilisateur
from models.specialite import creer_specialite
from models.medecin import creer_medecin
from models.patient import creer_patient
from models.creneau import creer_creneau

# Mot de passe commun pour les tests uniquement
PASSWORD = "SmartClinic123"

# Fuseau horaire de la clinique
MAROC = ZoneInfo("Africa/Casablanca")


# Fonction pour creer un compte sans doublon
def ajouter_utilisateur(nom, prenom, email, role):

    utilisateur = db.utilisateurs.find_one({"email": email})

    if utilisateur:
        return utilisateur["_id"]

    resultat = db.utilisateurs.insert_one(
        creer_utilisateur(
            nom, prenom, email, PASSWORD, role
        )
    )

    return resultat.inserted_id


# 1. Administrateur
ajouter_utilisateur(
    "Admin", "SmartClinic",
    "admin@smartclinic.ma", "admin"
)

print("Administrateur cree")


# 2. Secretaires
for i in range(1, 3):

    ajouter_utilisateur(
        f"Secretaire{i}", "Test",
        f"secretaire{i}@smartclinic.ma",
        "secretaire"
    )

print("Secretaires crees")


# 3. Specialites
specialites = [
    "Cardiologie",
    "Dermatologie",
    "Pediatrie",
    "Neurologie",
    "Medecine generale"
]

specialite_ids = []

for nom in specialites:

    db.specialites.update_one(
        {"nom": nom},
        {"$setOnInsert": creer_specialite(nom)},
        upsert=True
    )

    specialite = db.specialites.find_one({"nom": nom})
    specialite_ids.append(specialite["_id"])

print("Specialites creees")


# 4. Medecins
medecin_ids = []

for i in range(1, 21):

    utilisateur_id = ajouter_utilisateur(
        f"Medecin{i}", "Test",
        f"medecin{i}@smartclinic.ma",
        "medecin"
    )

    document = creer_medecin(
        utilisateur_id,
        specialite_ids[(i - 1) % 5],
        f"ORD-{i:04d}",
        f"Bureau {i}"
    )

    db.medecins.update_one(
        {"utilisateur_id": utilisateur_id},
        {"$setOnInsert": document},
        upsert=True
    )

    medecin = db.medecins.find_one(
        {"utilisateur_id": utilisateur_id}
    )

    medecin_ids.append(medecin["_id"])

print("20 medecins crees")


# 5. Patients
for i in range(1, 11):

    utilisateur_id = ajouter_utilisateur(
        f"Patient{i}", "Test",
        f"patient{i}@smartclinic.ma",
        "patient"
    )

    document = creer_patient(
        utilisateur_id,
        datetime(2000, 1, 1, tzinfo=timezone.utc),
        "F" if i % 2 == 0 else "M",
        "Casablanca"
    )

    db.patients.update_one(
        {"utilisateur_id": utilisateur_id},
        {"$setOnInsert": document},
        upsert=True
    )

print("10 patients crees")


# 6. Creneaux disponibles
# 5 jours, 10 creneaux par jour et par medecin

aujourdhui = datetime.now(MAROC)

for medecin_id in medecin_ids:

    for jour in range(1, 6):

        debut = (
            aujourdhui + timedelta(days=jour)
        ).replace(
            hour=9,
            minute=0,
            second=0,
            microsecond=0
        )

        for numero in range(10):

            date_debut = debut + timedelta(
                minutes=30 * numero
            )

            date_fin = date_debut + timedelta(
                minutes=30
            )

            document = creer_creneau(
                medecin_id,
                date_debut,
                date_fin
            )

            db.creneaux.update_one(
                {
                    "medecin_id": medecin_id,
                    "date_debut": date_debut
                },
                {"$setOnInsert": document},
                upsert=True
            )

print("Creneaux disponibles crees")
print("Initialisation terminee avec succes !")