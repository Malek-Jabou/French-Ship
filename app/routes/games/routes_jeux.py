from flask import Blueprint, render_template, session
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_mots as rq_mots
import services.mot_en_folie as mot_en_folie

# Create a blueprint instance
jeux_fr_bp = Blueprint('jeux_fr', __name__, static_folder="static", 
                       template_folder= "templates", url_prefix="/game")

@jeux_fr_bp.route("/five_letter_rush")
def jouer_letter_rush():
    return render_template("5_letter_rush.html")

@jeux_fr_bp.route('/word_frenzy')
def jouer_mot_en_folie():
    if not session.get("word_frenzy"):
        connexion_bd = obtenir_bd()
        mots_cinq_caracteres = rq_mots.obtenir_mots_cinq_caracteres(connexion_bd)
        solution = mot_en_folie.obtenir_mot_pour_jouer(mots_cinq_caracteres)

        session["word_frenzy"] = {
            "solution": solution,
            "essais": [],
            "couleurs_essais": [],
            "nb_max_tentatives": 6,
            "reussi": False,
            "termine": False
        }

    return render_template('word_frenzy.html')

@jeux_fr_bp.route("/crossword")
def jouer_mot_croise():
    return render_template("crossword.html")







