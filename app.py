from flask import Flask
from config import Config

from routes.auth import auth_bp
from routes.patient import patient_bp
from routes.medecin import medecin_bp
from routes.secretaire import secretaire_bp
from routes.admin import admin_bp

app = Flask(__name__)
app.config.from_object(Config)

# Enregistrement des Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(patient_bp)
app.register_blueprint(medecin_bp)
app.register_blueprint(secretaire_bp)
app.register_blueprint(admin_bp)


@app.route("/")
def index():
    return "Bienvenue sur SmartClinic360 !"


if __name__ == "__main__":
    app.run(debug=True)