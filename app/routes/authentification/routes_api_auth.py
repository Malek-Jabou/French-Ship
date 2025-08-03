from flask import Blueprint, render_template, redirect, session, url_for, request
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_auth as rq_auth


api_auth_bp = Blueprint('api_authentification', __name__, url_prefix="/api")

@api_auth_bp.route('/login', methods=["POST"])
def verifier_authentification():
    nom_utilisateur_courriel = request.form["nom-utilisateur"]
    mot_de_passe = request.form["mot-de-passe"]
    
    if not nom_utilisateur_courriel or not mot_de_passe:
        message = "Authentification was not possible. Data is missing"
        return render_template("login.html", authentification_erronnee=True, message=message)
    
    connexion = obtenir_bd()
    id_utilisateur = rq_auth.verifier_authentification(connexion, nom_utilisateur_courriel, mot_de_passe)

    if id_utilisateur == -1:
        message = "Wrong username/email and password combination"
        return render_template("login.html", authentification_erronnee=True, message=message)
    
    session["authentification"] = {
        "id_utilisateur": id_utilisateur,
        "authentifie": True
    }
    
    return redirect(url_for("main.home"))