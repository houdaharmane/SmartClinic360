from flask import Blueprint

secretaire_bp = Blueprint(
    "secretaire", __name__, url_prefix="/secretaire"
)

@secretaire_bp.route("/")
def index():
    return "Espace Secretaire - En cours de developpement"