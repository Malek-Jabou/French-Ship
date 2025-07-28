import random
from flask import Blueprint, render_template, request, jsonify, session, redirect
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_revision_mots as rq_revision_mots
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_profil as rq_profil
from domain.profil import Profil

main_bp = Blueprint('main', __name__, static_folder="static", 
                       template_folder= "templates")

@main_bp.route("/")
def home():
    return render_template("index.html")

@main_bp.route('/login')
def login():

    session["authentification"] = {
        "id_utilisateur": 2,
        "authentifie": True
    }

    return redirect('/')



@main_bp.route("/load_sentences")
def load_sentences():
    sample_exercices = random.sample(sentences, 5)
    questions = []
    for sentence, choices, correct in sample_exercices:
        questions.append({
            "sentence": sentence,
            "choices": choices,
            "correct": correct
        })
    return jsonify(questions)


@main_bp.route('/profil/<id_utilisateur>')
def profil(id_utilisateur):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    est_utilisateur = int(authentification.get("id_utilisateur")) == int(id_utilisateur)
    connexion_bd = obtenir_bd()
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    # TODO Obtenir listes publiques
    lists = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    mots_decouverts = rq_revision_mots.obtenir_nombre_mot_revise(connexion_bd, id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)

@main_bp.route('/profil')
def profil_utilisateur():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    est_utilisateur = True
    connexion_bd = obtenir_bd()
    id_utilisateur = authentification.get("id_utilisateur")
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    # TODO Obtenir listes publiques
    lists = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    mots_decouverts = rq_revision_mots.obtenir_nombre_mot_revise(connexion_bd, id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)

@main_bp.route('/manage_account')
def manage_account():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    return render_template('manage_account.html', profil=profil, id_utilisateur=id_utilisateur)

@main_bp.route('/bd/modifier_profil', methods=['POST'])
def modify_profil():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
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


@main_bp.route('/bd/reset_learning', methods=['POST'])
def reset_learning():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    resultat = rq_revision_mots.reinitialiser_apprentissage(connexion_bd, id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while resetting the list"}), 500
    return jsonify({"valide": True, "message": "Learning has been reset successfully"}), 200

@main_bp.route('/bd/delete_account', methods=['POST'])
def delete_account():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    resultat = rq_profil.retirer_compte(connexion_bd, id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while removing the account"}), 500
    return jsonify({"valide": True, "message": "Account has been removed successfully"}), 200

@main_bp.errorhandler(400)
def bad_request_error(e):
    return render_template("400.html"), 400

@main_bp.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500