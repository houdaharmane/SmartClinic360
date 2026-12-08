from database import db
from pymongo import ASCENDING, DESCENDING

# Comptes utilisateurs
db.utilisateurs.create_index("email", unique=True)

# Profils patients
db.patients.create_index("utilisateur_id", unique=True)

# Profils médecins
db.medecins.create_index("utilisateur_id", unique=True)

# Spécialités
db.specialites.create_index("nom", unique=True)

# Disponibilités des médecins
db.creneaux.create_index([
    ("medecin_id", ASCENDING),
    ("date_debut", ASCENDING)
], unique=True)

# Demandes de rendez-vous
db.demandes.create_index("statut")
db.demandes.create_index("patient_id")

# Rendez-vous confirmés
db.rendez_vous.create_index("demande_id", unique=True)

db.rendez_vous.create_index([
    ("medecin_id", ASCENDING),
    ("date_debut", ASCENDING)
])

# Historique médical
db.consultations.create_index([
    ("patient_id", ASCENDING),
    ("date_consultation", DESCENDING)
])

# Statistiques par spécialité
db.consultations.create_index([
    ("specialite_id", ASCENDING),
    ("date_consultation", ASCENDING)
])

# Notifications
db.notifications.create_index([
    ("utilisateur_id", ASCENDING),
    ("lu", ASCENDING)
])

print("Tous les index ont été créés avec succès !")