import random
from flask import Blueprint, render_template, jsonify, session, redirect
from app.utils.wotd_helpers import generate_wotd_url
from app.routes.word_research.routes_recherche_mots import recherche_mot_bp
from app.routes.word_of_the_day.word_route import obtenir_mot_du_jour
import database.query_modules.requetes_mots as rq_mots
from datetime import date
from database.base_de_donnees import obtenir_bd


main_bp = Blueprint('main', __name__, static_folder="static", 
                       template_folder= "templates")

@main_bp.route("/")
def home():
    connexion = obtenir_bd()
    mot_tuple = obtenir_mot_du_jour(connexion)  # (mot_francais, type_mot)

    mot_complet = None
    if mot_tuple:
        mot_complet = rq_mots.obtenir_mot_complet(connexion, *mot_tuple)

    return render_template("index.html", mot_du_jour=mot_complet)

@main_bp.app_context_processor
def inject_wotd_link():
    return {"wotd_link": generate_wotd_url()}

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

#@main_bp.errorhandler(400)
#def bad_request_error(e):
#    return render_template("400.html"), 400

@main_bp.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500