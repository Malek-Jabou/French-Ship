import random
import string
from flask import Flask, flash, render_template, request, jsonify, g, session, redirect
from flask_session import Session
from types import SimpleNamespace
from datetime import datetime, timedelta
import psycopg2
import mot_en_folie
from base_de_donnees import BaseDeDonnees
from mot import Mot
from revision_mot import RevisionMot
from profil import Profil
import json
import math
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

@app.route('/submit_words', methods=['POST'])
def submit_words():
    bd = BaseDeDonnees()
    liste_mots_autorises = bd.obtenir_mots()

    data = request.get_json()
    mot_recus = data.get('words', [])
    mots_valides = []
    lettres_imposees = data.get('letters', [])


    for w in mot_recus:
        w_clean = w.strip().lower()
        if w_clean not in liste_mots_autorises:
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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


@app.route('/word_frenzy')
def word_frenzy():
    if not session.get("word_frenzy"):
        bd = BaseDeDonnees()
        mots_cinq_caracteres = bd.obtenir_mots_cinq_caracteres()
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

@app.route('/word_definition')
def word_definition():
    mot = request.args.get('word', '').strip()
    type_mot = request.args.get('type', '').strip()

    if not mot or not type_mot:
        return render_template(
            'word_definition.html',
            word=mot,
            type_mot = type_mot,
            definition_obj=None
        )

    bd = BaseDeDonnees()
    mot_obj = bd.obtenir_mot(mot, type_mot)
    return render_template(
        'word_definition.html',
        word=mot,
        type_mot = type_mot,
        definition_obj=mot_obj
    )

@app.route('/suggest')
def suggest():
    bd = BaseDeDonnees()
    q = request.args.get('q', '').strip().lower()
    if not q:
        return jsonify([])

    results = bd.obtenir_apercu_mots_recherche(q)
    suggestions = [{"mot": m, "type_mot": t} for m, t in results]
    return jsonify(suggestions)

def make_pagination(current_page, total_pages, window=2):
    pages = []
    if total_pages <= 1:
        return pages

    pages.append(1)
    start = max(2, current_page - window)
    end   = min(total_pages - 1, current_page + window)

    if start > 2:
        pages.append(None)

    for p in range(start, end + 1):
        pages.append(p)

    if end < total_pages - 1:
        pages.append(None)

    pages.append(total_pages)
    return pages

@app.route('/research')
def research():
    q            = request.args.get('q', '').strip().lower()
    offset       = int(request.args.get('offset', 0))
    limit        = 10
    results      = []
    total        = 0

    if q:
        bd        = BaseDeDonnees()
        all_apercus = bd.obtenir_apercu_mots()
        filtered  = [(m, t) for m, t in all_apercus if m.lower().startswith(q)]
        total     = len(filtered)
        slice_    = filtered[offset:offset + limit]
        results   = [{"mot": m, "type_mot": t} for m, t in slice_]

    total_pages  = math.ceil(total / limit) if total else 0
    current_page = (offset // limit) + 1 if total else 0
    pages        = make_pagination(current_page, total_pages)

    return render_template(
        'recherche.html',
        query=current_page and q or '',
        results=results,
        offset=offset,
        limit=limit,
        total=total,
        total_pages=total_pages,
        current_page=current_page,
        pages=pages
    )

if __name__ == '__main__':
    app.run(debug=True)

@app.route('/login')
def login():

    session["authentification"] = {
        "id_utilisateur": 2,
        "authentifie": True
    }

    return app.redirect('/')

@app.route('/learn/list/<int:id_liste>')
def learn_list(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    bd = base_de_donnees.BaseDeDonnees()

    if bd.utilisateur_possede_liste(id_liste, authentification.get("id_utilisateur")):
        liste_contient_mots = bd.liste_contient_mots(id_liste)
        return render_template('list_learning.html', id_liste=id_liste, liste_contient_mots=liste_contient_mots)
    else:
        return redirect('/')

@app.route('/list/<int:id_liste>/data', methods=['GET'])
def get_list_data(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    bd = BaseDeDonnees()

    if bd.utilisateur_possede_liste(id_liste, authentification.get("id_utilisateur")):
        liste_mots = bd.obtenir_liste_complete(id_liste)
        return jsonify([mot.convertir_vers_dictionnaire() for mot in liste_mots.mots])
    else:
        return redirect('/')

@app.route('/learn/list/submit_new_word_learned', methods=['POST'])
def submit_new_word_learned():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    donnees_mot_appris = request.get_json()

    bd = BaseDeDonnees()

    if donnees_mot_appris:
        mot_recu = Mot(
            donnees_mot_appris["mot"], donnees_mot_appris["type_mot"],
            set(donnees_mot_appris["traductions"]), set(donnees_mot_appris["synonymes"]),
            set(donnees_mot_appris["antonymes"]), set(donnees_mot_appris["exemples_phrase"])
        )

        nouveau_mot_revision = RevisionMot(mot_recu)
        bd.ajouter_mot_pour_revision(authentification.get("id_utilisateur"), nouveau_mot_revision)

        return jsonify({"status": "ok"})

    return jsonify({})

@app.route('/learn/review_words_seen')
def review_words_seen():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    bd = BaseDeDonnees()
    pret_pour_revision = bd.existe_pret_a_reviser(authentification.get("id_utilisateur"))

    return render_template("word_reviews.html", pret_pour_revision=pret_pour_revision)

@app.route('/learn/review/data', methods=['GET'])
def get_word_reviews_data():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    bd = BaseDeDonnees()
    mots_a_reviser = bd.obtenir_mots_a_reviser(authentification.get("id_utilisateur"))

    return jsonify([revision_mot.convertir_vers_dictionnaire() for revision_mot in mots_a_reviser])

@app.route('/learn/review/submit_self_review', methods=['POST'])
def submit_self_review():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    donnees_mot_revise = request.get_json()

    if (donnees_mot_revise):
        mot_recu = Mot(
            donnees_mot_revise["obj_mot"]["mot"], donnees_mot_revise["obj_mot"]["type_mot"],
            set(donnees_mot_revise["obj_mot"]["traductions"]), set(donnees_mot_revise["obj_mot"]["synonymes"]),
            set(donnees_mot_revise["obj_mot"]["antonymes"]), set(donnees_mot_revise["obj_mot"]["exemples_phrase"])
        )
        mot_revise_courant = RevisionMot(mot_recu, donnees_mot_revise["facteur_aisance"],
            donnees_mot_revise["intervalle_revision"]
        )

        nouvelle_intervalle = mot_revise_courant.obtenir_nouvelle_intervalle(donnees_mot_revise["qualite"])
        prochaine_revision = RevisionMot(mot_revise_courant.obj_mot, nouvelle_intervalle[0], nouvelle_intervalle[1])
        db = BaseDeDonnees()
        db.mettre_a_jour_mot_revision(authentification.get("id_utilisateur"), prochaine_revision)

        return jsonify({"status": "ok"})

    return jsonify({})





@app.route('/bd/ajouter_liste', methods=['POST'])
def ajouter_liste_bd():
    donnees = request.get_json()
    nom_liste = donnees.get("nom_liste")
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    if not nom_liste:
        return jsonify({
                "message": "List name is required.",
                "valide": False
            }), 400
    bd = base_de_donnees.BaseDeDonnees()
    resultat = bd.creer_liste_mots(id_utilisateur, nom_liste)
    if resultat == -2:
        return jsonify({
            "message": "You already have a list with this name.",
            "valide": False
        }), 409
    if resultat == -1:
        return jsonify({
            "message": "An error occurred while creating the list.",
            "valide": False
        }), 500
    return jsonify({
        "message": f"The list '{nom_liste}' has been successfully created.",
        "valide": True,
        "id_liste": resultat
    }), 200


@app.route('/ajouter_liste', methods=['GET'])
def ajouter_liste():
    authentification = session.get("authentification")
    if not session.get('authentification'):
        return redirect('/login')
    return render_template("ajouter_liste.html")

@app.route('/ajouter_mot_liste/<mot>/<type_mot>', methods=['GET'])
def ajouter_mot_liste(mot, type_mot):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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


@app.route('/exercices_fr', methods=['GET'])
def exercices():
    return render_template("exercices_fr.html")

@app.route("/load_sentences")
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    for val in request.form.getlist("mots-selection"):
        mot, type = val.split("|")
        mot = unquote(mot)
        type = unquote(type)
        b = base_de_donnees.BaseDeDonnees()
        b.supprimer_mot_liste(mot, type, id_liste)
    return redirect(f'/gerer_liste/{id_liste}')


@app.route('/manager_listes')
def manager_listes():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
             return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    tab = request.args.get('tab', 'personal')
    b = base_de_donnees.BaseDeDonnees()
    lists_for_tab = b.obtenir_listes_mot_utilisateur(id_utilisateur)
    return render_template(
        'manager_listes.html',
        lists=lists_for_tab
    )


@app.route('/retirer_listes', methods=['POST'])
def retirer_listes():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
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

@app.route('/section_apprendre', methods=['GET'])
def section_apprendre():
    return render_template('section_apprendre.html')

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

@app.route('/profil/<id_utilisateur>')
def profil(id_utilisateur):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    est_utilisateur = int(authentification.get("id_utilisateur")) == int(id_utilisateur)
    b = BaseDeDonnees()
    profil = b.obtenir_profil(id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    b = BaseDeDonnees()
    # TODO Obtenir listes publiques
    lists = b.obtenir_listes_mot_utilisateur(id_utilisateur)
    b = BaseDeDonnees()
    mots_decouverts = b.obtenir_nombre_mot_revise(id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)

@app.route('/profil')
def profil_utilisateur():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    est_utilisateur = True
    b = BaseDeDonnees()
    id_utilisateur = authentification.get("id_utilisateur")
    profil = b.obtenir_profil(id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    b = BaseDeDonnees()
    # TODO Obtenir listes publiques
    lists = b.obtenir_listes_mot_utilisateur(id_utilisateur)
    b = BaseDeDonnees()
    mots_decouverts = b.obtenir_nombre_mot_revise(id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)

@app.route('/manage_account')
def manage_account():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    b = BaseDeDonnees()
    profil = b.obtenir_profil(id_utilisateur)
    if profil == None:
        return redirect('/') # Previent si le cookie possède un id_user invalide
    return render_template('manage_account.html', profil=profil, id_utilisateur=id_utilisateur)

@app.route('/bd/modifier_profil', methods=['POST'])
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
    b = BaseDeDonnees()
    resultat = b.modifier_profil(id_utilisateur, profil)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while saving changes"}), 500
    return jsonify({"valide": True, "message": "Saved successfully"}), 200


@app.route('/bd/reset_learning', methods=['POST'])
def reset_learning():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    b = BaseDeDonnees()
    resultat = b.reinitialiser_apprentissage(id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while resetting the list"}), 500
    return jsonify({"valide": True, "message": "Learning has been reset successfully"}), 200

@app.route('/bd/delete_account', methods=['POST'])
def delete_account():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    b = BaseDeDonnees()
    resultat = b.retirer_compte(id_utilisateur)
    if not resultat:
        return jsonify({"valide": False, "message": "Error while removing the account"}), 500
    return jsonify({"valide": True, "message": "Account has been removed successfully"}), 200

@app.route('/copier_liste/<int:list_id>')
def copier_liste(list_id):
    # verifier que la liste soit publique
    # Si pas public, ...
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    b = BaseDeDonnees()
    list = b.obtenir_liste_complete(list_id)
    return render_template('copier_liste.html', liste=list)


@app.route('/bd/copier_liste', methods=['POST'])
def bd_copier_liste():
    # Check Authentification
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    # Get données et le id_utilisateur
    id_utilisateur = authentification.get("id_utilisateur")
    donnees_liste = request.get_json()
    if donnees_liste is None:
        return jsonify({"valide": False, "message": "Invalid body sent"}), 400
    title = donnees_liste.get("title", "").strip()
    if len(title) == 0:
        return jsonify({"valide": False, "message": "Error: cannot create a list with an empty name"}), 400
    id_liste_a_copier = donnees_liste.get("id_liste", "").strip()
    # créer la nouvelle liste de mot
    b = BaseDeDonnees()
    id_nouvelle_liste = b.creer_liste_mots(id_utilisateur, title)
    if (id_nouvelle_liste == -1):
        return jsonify({"valide": False, "message": "Error while creating a new list"}), 500
    # obtenir les mots de la liste a copier
    liste = b.obtenir_liste_complete(id_liste_a_copier)
    resultat = b.copier_liste_mots(id_nouvelle_liste, liste.mots)
    if not resultat:
        # retirer la liste qui a été créer
        b.supprimer_liste_mots(id_utilisateur, id_nouvelle_liste)
        return jsonify({"valide": False, "message": "Error while copying the words in your list"}), 500
    return jsonify({"valide": True, "message": "The list has been copied successfully"}), 200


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
