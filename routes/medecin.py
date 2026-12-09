from flask import Blueprint

medecin_bp = Blueprint(
    "medecin", __name__, url_prefix="/medecin"
)

@medecin_bp.route("/")
def index():
    return "Espace Medecin - En cours de developpement"