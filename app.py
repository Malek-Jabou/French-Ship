import random
import string
from flask import Flask, render_template, request, jsonify, g, session, redirect
from flask_session import Session
import psycopg2
import mot_en_folie
import json
from pathlib import Path


app = Flask(__name__)

DATA_PATH = Path(__file__).parent / 'static' / 'test' / 'fake_bd.json'
with open(DATA_PATH, encoding='utf-8') as f:
    WORDS = json.load(f)

VALID_WORDS = {
    "pomme", "banane", "chat", "chien", "oiseau", "voiture", "maison",
    "école", "livre", "stylo", "fenêtre", "porte", "table", "chaise",
    "fromage", "pain", "eau", "lait", "café", "thé", "ville", "village",
    "route", "train", "avion", "vélo", "fleur", "arbre", "jardin",
    "soleil", "lune", "étoile", "ciel", "nuage", "pluie", "neige",
    "montagne", "rivière", "mer", "océan", "ordinateur", "clavier",
    "souris", "écran", "portable", "téléphone", "musique", "chanson",
    "amour", "joie", "peur", "colère", "travail", "étude", "jeu",
    "famille", "ami", "enfant", "homme", "femme", "bébé", "professeur",
    "élève", "langue", "français", "anglais", "heure", "minute",
    "seconde", "matin", "soir", "nuit", "jour", "semaine", "mois",
    "année", "main", "tête", "jambe", "bras", "pied", "ventre",
    "yeux", "nez", "bouche", "oreille", "santé", "maladie", "médecin"
}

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




 # TODO replace with the data base of words
mots_wordle = ["salut", "carte", "pomme", "sapin", "essai", "croix", "mange", "baise", "porno"]

app.config["SECRET_KEY"] = "Mon-bide-est-remplit-de-joie"
app.config["SESSION_TYPE"] = "filesystem"

Session(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/5_letter_rush")
def letter_rush():
    return render_template("5_letter_rush.html")

@app.route("/Crossword")
def crossword():
    return render_template("crossword.html")

@app.route("/frenzy")
def frenzy():
    return render_template("frenzy.html")

@app.route("/memory_shuffle")
def memory_shuffle():
    return render_template("memory_shuffle.html")

@app.route('/word_definition')
def word_definition():
    word = request.args.get('word', '').strip()

    # cherche le mot dans la liste
    definition_obj = next(
        (item for item in WORDS if item['mot'].lower() == word.lower()),
        None
    )

    return render_template(
        'word_definition.html',
        word=word,
        definition_obj=definition_obj or {}
    )

@app.route('/wordle')
def wordle():
    if not session.get("wordle"):
        solution = mot_en_folie.obtenir_mot_pour_jouer(mots_wordle)

        session["wordle"] = {
            "solution": solution,
            "essais": [],
            "couleurs_essais": [],
            "nb_max_tentatives": 6,
            "reussi": False,
            "termine": False
        }

    return render_template('wordle.html')

@app.route('/wordle/reset_game')
def reset_wordle():
    session.pop("wordle", None)
    return redirect("/wordle")

@app.route('/wordle/state', methods=['GET'])
def get_wordle_state():
    if not session.get("wordle"):
        return redirect("/wordle")

    session_jeu = session.get("wordle")

    return jsonify({
        "essais": session_jeu["essais"],
        "couleurs_essais": session_jeu["couleurs_essais"],
        "reussi": session_jeu["reussi"],
        "termine": session_jeu["termine"]
    })

@app.route('/wordle/get_solution', methods=['GET'])
def get_wordle_solution():

    session_jeu = session.get("wordle")

    if not session_jeu or not session_jeu.get("termine"):
        return redirect("wordle")

    return jsonify({
        "solution": session_jeu.get("solution")
    })


@app.route('/wordle/submit_try', methods=['POST'])
def submit_wordle_try():

    if not session.get("wordle"):
        return redirect("wordle")

    donnees_essai_recu = request.get_json()
    session_jeu = session.get("wordle")

    if (session_jeu.get("termine")):
        return jsonify({})

    if donnees_essai_recu:
        essai_recu = donnees_essai_recu["essai"]

        if (mot_en_folie.valider_essai(essai_recu)):

            resultat_essai = mot_en_folie.evaluer_essai(essai_recu, session_jeu.get("solution"))
            couleurs_lettres = [resultat.value for resultat in resultat_essai]

            session_jeu["essais"].append(essai_recu)
            session_jeu["couleurs_essais"].append(couleurs_lettres)
            session_jeu["reussi"] = session_jeu["termine"] = mot_en_folie.verifier_essai_gagnant(resultat_essai)

            if len(session_jeu.get("essais")) >= session_jeu.get("nb_max_tentatives"):
                session_jeu["termine"] = True

            donnees_resultat_essai = jsonify({
                "nb_essais": len(session_jeu.get("essais")),
                "couleurs_lettres": couleurs_lettres,
                "reussi": session_jeu.get("reussi"),
                "termine": session_jeu.get("termine")
            })

            return donnees_resultat_essai
        else:
            return jsonify({})
    else:
        return jsonify({})


@app.route('/research')
def research():
    q = request.args.get('q', '').strip().lower()
    results = []
    if q:
        results = [
          item for item in WORDS
          if item['mot'].lower().startswith(q)
        ]
    return render_template('recherche.html', query=q, results=results)


@app.route("/research", methods=["POST"])
def research_post():
    query = request.form.get("query") # TODO complete

@app.route('/speed_game')
def speed_game():
    return render_template('jeu_vitesse.html')

@app.route('/submit_words', methods=['POST'])
def submit_words():
    data = request.get_json()
    mot_recus = data.get('words', [])
    mots_valides = []
    lettres_imposees = data.get('letters', [])


    for w in mot_recus:
        w_clean = w.strip().lower()
        if w_clean not in VALID_WORDS:
            continue
        lettres_utilisees = set(w_clean) & set(lettres_imposees)
        if len(lettres_utilisees) >= 3:
            mots_valides.append(w_clean)

    nb_mot = len(mots_valides)

    print("Reçus:", mot_recus)
    print("Lettres imposées:", lettres_imposees)

    print("Valid words found:", mots_valides)
    return jsonify({
        'message': f"You submitted {nb_mot} valid word(s)!",
        'valid_words': mots_valides
    })


@app.route('/get_letters', methods=['GET'])
def get_letters():
    letters = random.sample(string.ascii_lowercase, 5)
    return jsonify({'letters': letters})

@app.route('/exercices_fr', methods=['GET'])
def exercices():
    return render_template("exercices_fr.html")

@app.route("/load_sentences")
def load_sentences():
    print("Type of sentences:", type(sentences))
    print("Length of sentences:", len(sentences))
    sample_exercices = random.sample(sentences, 5)
    questions = []
    for sentence, choices, correct in sample_exercices:
        questions.append({
            "sentence": sentence,
            "choices": choices,
            "correct": correct
        })
    return jsonify(questions)

"""
def get_db():
    if 'db' not in g:
        #g.db = psycopg2.connect(**DB_CONFIG)
   # return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

"""


@app.errorhandler(400)
def bad_request_error(e):
    return render_template("400.html"), 400

@app.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)
