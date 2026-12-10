from datetime import datetime, timedelta, timezone

from constants import (
    PRIORITES,
    ORDRE_PRIORITES,
    DELAIS_PRIORITES
)


def calculer_deadline(priorite, date_demande=None):

    # Vérification de la priorité
    if priorite not in PRIORITES:
        raise ValueError("Priorité invalide")

    # Date de référence
    if date_demande is None:
        date_demande = datetime.now(timezone.utc)

    # Récupération du délai
    delai = DELAIS_PRIORITES[priorite]

    # Calcul de la deadline
    return date_demande + timedelta(hours=delai)


def obtenir_ordre_priorite(priorite):

    return ORDRE_PRIORITES[priorite]


def verifier_deadline(date_rendez_vous, deadline):

    if deadline is None:
        return True

    return date_rendez_vous <= deadline