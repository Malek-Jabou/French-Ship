from flask import Blueprint, redirect, session, url_for, request, jsonify
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_profil as rq_profil
import database.query_modules.requetes_revision_mots as rq_revision_mots
from domain.profil import Profil

api_profil_bp = Blueprint('api_profil', __name__, url_prefix="/api/profile")

@api_profil_bp.route('/modify_personal_data', methods=['POST'])
def modifier_profil():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")

    donnees_profil = request.get_json()
    nom = donnees_profil.get("nom", "").strip()
    prenom = donnees_profil.get("prenom", "").strip()
    pays = donnees_profil.get("pays", "").strip()
    biographie = donnees_profil.get("biographie", "").strip()
    if len(nom) > 100 or len(prenom) > 100 or len(pays) > 100:
        return jsonify({"valide": False, "message": "At least one field is too long"}), 400
    profil = Profil(nom, prenom, pays, "", biographie)
    connexion_bd = obtenir_bd()
    resultat = rq_profil.modifier_profil(connexion_bd, id_utilisateur, profil)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while saving changes"}), 500
    return jsonify({"valide": True, "message": "Saved successfully"}), 200

@api_profil_bp.route('/reset_learning_data', methods=['POST'])
def reinitialiser_apprentissage():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    resultat = rq_revision_mots.reinitialiser_apprentissage(connexion_bd, id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while resetting the list"}), 500
    return jsonify({"valide": True, "message": "Learning has been reset successfully"}), 200

@api_profil_bp.route('/delete_account', methods=['POST'])
def supprimer_compte():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    resultat = rq_profil.retirer_compte(connexion_bd, id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while removing the account"}), 500
    session.pop("authentification", None)
    return jsonify({"valide": True, "message": "Account has been removed successfully"}), 200