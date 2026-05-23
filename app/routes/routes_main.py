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

sentences = [
    ["Je ___ à l'école.", ["vais", "va", "allez"], ["vais"]],
    ["Elle ___ gentille.", ["suis", "es", "est"], ["est"]],
    ["Nous ___ un chien.", ["ai", "avons", "avez"], ["avons"]],
    ["Ils ___ fatigués.", ["sommes", "sont", "êtes"], ["sont"]],
    ["Tu ___ bien ce livre.", ["lis", "lit", "lisez"], ["lis"]],
    ["Vous ___ un bon repas.", ["fais", "faites", "fait"], ["faites"]],
    ["On ___ au cinéma demain.", ["vas", "va", "allez"], ["va"]],
    ["Marie ___ une robe bleue.", ["porte", "portons", "portez"], ["porte"]],
    ["Je ___ mon ami.", ["vois", "voit", "voyez"], ["vois"]],
    ["Nous ___ souvent au parc.", ["allons", "allez", "va"], ["allons"]],
    ["Tu ___ une pomme.", ["mange", "manges", "mangent"], ["manges"]],
    ["Ils ___ tard le soir.", ["dors", "dorment", "dormez"], ["dorment"]],
    ["Elle ___ bien la chanson.", ["chante", "chantes", "chantons"], ["chante"]],
    ["Vous ___ votre sac.", ["perds", "perdez", "perdu"], ["perdez"]],
    ["Nous ___ la télévision.", ["regardons", "regarde", "regardent"], ["regardons"]],
    ["Je ___ du piano.", ["joue", "joues", "jouent"], ["joue"]],
    ["Ils ___ en France.", ["vivons", "vivent", "vive"], ["vivent"]],
    ["Tu ___ très vite.", ["cours", "court", "courent"], ["cours"]],
    ["Elle ___ souvent du café.", ["boit", "bois", "buvons"], ["boit"]],
    ["Nous ___ un gâteau.", ["faisons", "faites", "font"], ["faisons"]],
    ["Vous ___ bien le français.", ["parlez", "parlons", "parle"], ["parlez"]],
    ["Il ___ la porte.", ["ouvre", "ouvres", "ouvrons"], ["ouvre"]],
    ["Je ___ un film ce soir.", ["regarde", "regardes", "regardons"], ["regarde"]],
    ["Tu ___ ton téléphone.", ["oublie", "oublies", "oubliez"], ["oublies"]],
    ["Ils ___ à la plage.", ["allez", "vont", "vas"], ["vont"]],
    ["Elle ___ son frère.", ["aime", "aimes", "aimons"], ["aime"]],
    ["Nous ___ à Paris demain.", ["allons", "allez", "va"], ["allons"]],
    ["Vous ___ bien les devoirs.", ["faites", "faisons", "fait"], ["faites"]],
    ["Il ___ très tard.", ["rentre", "rentres", "rentrez"], ["rentre"]],
    ["Je ___ mon café sans sucre.", ["prends", "prend", "prenez"], ["prends"]]
]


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
def afficher_erreur_not_found(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500