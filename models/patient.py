def creer_patient(utilisateur_id, date_naissance, sexe, adresse=""):
    return {
        "utilisateur_id": utilisateur_id,
        "date_naissance": date_naissance,
        "sexe": sexe,
        "adresse": adresse,
        "groupe_sanguin": None,
        "allergies": []
    }