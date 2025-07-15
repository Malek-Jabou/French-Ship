import random
import string
from flask import Flask, flash, render_template, request, jsonify, g, session, redirect
from flask_session import Session
from types import SimpleNamespace
from datetime import datetime, timedelta
import psycopg2
from . import mot_en_folie
import json
from pathlib import Path
from . import base_de_donnees
from urllib.parse import unquote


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

@app.route("/crossword")
def crossword():
    return render_template("crossword.html")

def make_fake_lists():
    """
    Returns a list of SimpleNamespace objects for stubbed lists,
    each with: id, title, item_count, likes, creator, created_at.
    """
    now = datetime.now()
    return [
        SimpleNamespace(
            id=1,
            title="Liste de vocabulaire",
            item_count=12,
            likes=8,
            creator="alice",
            created_at=now - timedelta(days=1)
        ),
        SimpleNamespace(
            id=2,
            title="Expressions courantes",
            item_count=5,
            likes=15,
            creator="bob",
            created_at=now - timedelta(days=5)
        ),
        SimpleNamespace(
            id=3,
            title="Verbes irréguliers",
            item_count=0,
            likes=0,
            creator="carol",
            created_at=now - timedelta(days=10)
        ),
    ]

@app.route('/tableau_listes')
def tableau_listes():
    id_utilisateur = 1 # session.get('authentification')
    #if id_utilisateur == None:
    #    return redirect('/login')
    # tab par defaut ouverte
    tab = request.args.get('tab', 'personal')

    # Les tabulations a ajouter (changer pour preferes? Maybe dont even need)
    counts = {
        'contributed': 4,
        'starred':     2,
        'personal':    3,
        'member':      5,
        'inactive':    1
    }

    b = base_de_donnees.BaseDeDonnees()
    print(session.get('authentification'))
    lists_for_tab = b.obtenir_listes_mot_utilisateur(id_utilisateur)

    return render_template(
        'tableau_listes.html',
        active_tab=tab,
        counts=counts,
        lists=lists_for_tab
    )

@app.route('/listes_data')
def listes_data():
    """
    JSON endpoint returning all lists (id & title only)
    for your external autocomplete script.
    """
    data = [
        {"id": lst.id, "title": lst.title}
        for lst in make_fake_lists()
    ]
    return jsonify(data)

@app.route('/liste/<int:list_id>')
def liste(list_id):
    """
    Detail stub for a single list.
    """
    return f"Page de détails pour la liste #{list_id}"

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

@app.route('/word_frenzy')
def word_frenzy():
    if not session.get("word_frenzy"):
        solution = mot_en_folie.obtenir_mot_pour_jouer(mots_wordle)

        session["word_frenzy"] = {
            "solution": solution,
            "essais": [],
            "couleurs_essais": [],
            "nb_max_tentatives": 6,
            "reussi": False,
            "termine": False
        }

    return render_template('word_frenzy.html')

@app.route('/word_frenzy/reset_game')
def reset_wordle():
    session.pop("word_frenzy", None)
    return redirect("/word_frenzy")

@app.route('/word_frenzy/state', methods=['GET'])
def get_wordle_state():
    if not session.get("word_frenzy"):
        return redirect("/word_frenzy")

    session_jeu = session.get("word_frenzy")

    return jsonify({
        "essais": session_jeu["essais"],
        "couleurs_essais": session_jeu["couleurs_essais"],
        "reussi": session_jeu["reussi"],
        "termine": session_jeu["termine"]
    })

@app.route('/word_frenzy/get_solution', methods=['GET'])
def get_wordle_solution():

    session_jeu = session.get("word_frenzy")

    if not session_jeu or not session_jeu.get("termine"):
        return redirect("word_frenzy")

    return jsonify({
        "solution": session_jeu.get("solution")
    })


@app.route('/word_frenzy/submit_try', methods=['POST'])
def submit_wordle_try():

    if not session.get("word_frenzy"):
        return redirect("word_frenzy")

    donnees_essai_recu = request.get_json()
    session_jeu = session.get("word_frenzy")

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


@app.route('/bd/ajouter_liste', methods=['POST'])
def ajouter_liste_bd():
    donnees = request.get_json()
    nom_liste = donnees.get("nom_liste")
    id_utilisateur = session.get("authentification")
    if not id_utilisateur:
        redirect('/login')
    if not nom_liste:
        return jsonify({
                "message": "Le nom de la liste est requis.",
                "valide": False
            }), 400
    bd = base_de_donnees.BaseDeDonnees()
    resultat = bd.creer_liste_mots(id_utilisateur, nom_liste)
    if resultat == -2:
        return jsonify({
            "message": "Vous avez déjà une liste avec ce nom.",
            "valide": False
        }), 409
    if resultat == -1:
        return jsonify({
            "message": "Une erreur est survenue lors de la création de la liste.",
            "valide": False
        }), 500
    return jsonify({
        "message": f"La liste '{nom_liste}' a été ajoutée avec succès.",
        "valide": True,
        "id_liste": resultat
    }), 200


@app.route('/ajouter_liste', methods=['GET'])
def ajouter_liste():
    if not session.get('authentification'):
        return redirect('/login')
    return render_template("ajouter_liste.html")

@app.route('/ajouter_mot_liste/<mot>/<type_mot>', methods=['GET'])
def ajouter_mot_liste(mot, type_mot):
    #if not session.get('authentification'):
    #    return redirect('/login')
    id_utilisateur = 1
    bd = base_de_donnees.BaseDeDonnees()
    mot = unquote(mot)
    type_mot = unquote(type_mot)
    resultat = bd.obtenir_listes_mot_utilisateur(id_utilisateur)
    return render_template("ajouter_mot_liste.html", mot=mot, type_mot=type_mot, lists=resultat)

def possede_liste(listes_utilisateur, id_utilisateur, list_id):
    possede_liste = False
    for list in listes_utilisateur:
        if list.id == list_id:
            possede_liste = True
            break
    return possede_liste

@app.route('/traiter_ajout_mot/<mot>/<type_mot>', methods=['POST'])
def traiter_ajout_mot(mot, type_mot):
    #if not session.get('authentification'):
    #   return redirect('/login')
    id_utilisateur = 1
    id_listes = request.form.getlist('id_listes')

    mot = unquote(mot)
    type_mot = unquote(type_mot)
    i = 0
    for id_liste in id_listes:
        try:
            id_liste = int(id_liste)
        except ValueError:
            continue
        b = base_de_donnees.BaseDeDonnees()
        listes_utilisateur = b.obtenir_listes_mot_utilisateur(id_utilisateur)
        if not possede_liste(listes_utilisateur, id_utilisateur, id_liste):
            continue
        bd = base_de_donnees.BaseDeDonnees()
        if bd.ajouter_mot_liste(mot.lower(), type_mot.lower(), id_liste):
            i += 1
    chaine = f'Le mot {mot} a été ajouté avec succès dans {i} listes'
    flash(chaine, "success")
    return redirect('/tableau_listes')

@app.route('/consulter_liste/<int:list_id>', methods=['GET'])
def consulter_liste(list_id):
    #if not session.get('authentification'):
    #   return redirect('/login')
    id_utilisateur = 1
    bd = base_de_donnees.BaseDeDonnees()
    listes_utilisateur = bd.obtenir_listes_mot_utilisateur(id_utilisateur)


    if possede_liste(listes_utilisateur, id_utilisateur, list_id):
        b = base_de_donnees.BaseDeDonnees()
        liste = b.obtenir_liste_complete(list_id)
        return render_template('consulter_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')


@app.route('/gerer_liste/<int:liste_id>', methods=['GET'])
def gerer_liste(liste_id):
    #if not session.get('authentification'):
    #   return redirect('/login')
    id_utilisateur = 1
    bd = base_de_donnees.BaseDeDonnees()
    listes_utilisateur = bd.obtenir_listes_mot_utilisateur(id_utilisateur)
    if possede_liste(listes_utilisateur, id_utilisateur, liste_id):
        b = base_de_donnees.BaseDeDonnees()
        liste = b.obtenir_liste_complete(liste_id)
        return render_template('gerer_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')


@app.route('/supprimer_liste/<int:liste_id>', methods=['GET', 'POST'])
def supprimer_liste(liste_id):
    #if not session.get('authentification'):
    #   return redirect('/login')
    id_utilisateur = 1
    bd = base_de_donnees.BaseDeDonnees()
    listes_utilisateur = bd.obtenir_listes_mot_utilisateur(id_utilisateur)
    if not possede_liste(listes_utilisateur, id_utilisateur, liste_id):
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')

    b = base_de_donnees.BaseDeDonnees()
    if request.method == 'POST':
        chaine = ""
        if b.supprimer_liste_mots(id_utilisateur, liste_id):
            chaine = f'La liste a bien été supprimée'
        else:
            chaine = f'Une erreur est survenue lors de la suppression de la liste de mot'
        flash(chaine)
        return redirect('/tableau_listes')
    else: # get
        liste = b.obtenir_liste_complete(liste_id)
        return render_template('supprimer_liste.html', liste=liste)


@app.route('/retirer_mots/<int:id_liste>', methods=['POST'])
def retirer_mots(id_liste):
    #if not session.get('authentification'):
    #   return redirect('/login')
    id_utilisateur = 1
    for val in request.form.getlist("mots-selection"):
        mot, type = val.split("|")
        mot = unquote(mot)
        type = unquote(type)
        b = base_de_donnees.BaseDeDonnees()
        b.supprimer_mot_liste(mot, type, id_liste)
    return redirect(f'/gerer_liste/{id_liste}')


@app.route('/manager_listes')
def manager_listes():
    id_utilisateur = 1 # session.get('authentification')
    #if id_utilisateur == None:
    #    return redirect('/login')
    # tab par defaut ouverte
    tab = request.args.get('tab', 'personal')
    b = base_de_donnees.BaseDeDonnees()
    lists_for_tab = b.obtenir_listes_mot_utilisateur(id_utilisateur)
    return render_template(
        'manager_listes.html',
        lists=lists_for_tab
    )


@app.route('/retirer_listes', methods=['POST'])
def retirer_listes():
     #if not session.get('authentification'):
     #   return redirect('/login')
     id_utilisateur = 1
     for id_liste in request.form.getlist("liste-selection"):
         try:
            id_liste = int(id_liste)
         except ValueError:
            continue

         bd = base_de_donnees.BaseDeDonnees()
         listes_utilisateur = bd.obtenir_listes_mot_utilisateur(id_utilisateur)
         if possede_liste(listes_utilisateur, id_utilisateur, id_liste):
             b = base_de_donnees.BaseDeDonnees()
             b.supprimer_liste_mots(id_utilisateur, id_liste)
     return redirect('/manager_listes')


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

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)
