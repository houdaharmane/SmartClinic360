from flask import Blueprint

patient_bp = Blueprint(
    "patient", __name__, url_prefix="/patient"
)

@patient_bp.route("/")
def index():
    return "Espace Patient - En cours de developpement"