from flask import Blueprint, render_template, redirect, session, url_for, request, jsonify
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_auth as rq_auth
import database.query_modules.requetes_profil as rq_profil
import bcrypt
from services.creation_compte import CreationCompte
from domain.profil import Profil

api_auth_bp = Blueprint('api_authentification', __name__, url_prefix="/api")

@api_auth_bp.route('/login', methods=["POST"])
def verifier_authentification():
    nom_utilisateur_courriel = request.form["nom-utilisateur"]
    mot_de_passe = request.form["mot-de-passe"]
    
    if not nom_utilisateur_courriel or not mot_de_passe:
        message = "Authentication was not possible. Data is missing"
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

@api_auth_bp.route('/login/disconnect')
def effectuer_deconnexion():
    session.pop("authentification", None)
    return redirect(url_for("main.home"))

@api_auth_bp.route('/register', methods=["POST"])
def verifier_creation_compte():
    nouveau = CreationCompte(
        request.form["nom-utilisateur"],
        request.form["courriel"],
        request.form["mot-de-passe"],
        request.form["mot-passe-confirmation"],
        request.form["prenom-personne"],
        request.form["nom-personne"])
    
    profil = Profil(nouveau.nom_personne, nouveau.prenom_personne, "", "", "")

    if not nouveau.verifier_champs_presents():
        message = "Account registration was not possible. Data is missing"
        return render_template("register_account.html", creation_erronnee=True, message=message)
    
    if not nouveau.verifier_champs_valides():
        message = "Account registration was not possible. Some data is invalid or corrupt"
        return render_template("register_account.html", creation_erronnee=True, message=message)
    
    connexion = obtenir_bd()
    id_utilisateur = rq_profil.ajouter_utilisateur(
        connexion, nouveau.nom_utilisateur, 
        nouveau.courriel, bcrypt.hashpw(nouveau.mot_de_passe.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8"))
    rq_profil.ajouter_profil(connexion, id_utilisateur, profil)

    message = "Account creation succeeded! You may login on your new account"
    return render_template("register_account.html", creation_reussie=True, message=message)