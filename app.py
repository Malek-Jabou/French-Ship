import random
import string
from flask import Flask, render_template, request, jsonify, g, session, redirect
from flask_session import Session
import psycopg2
import mot_en_folie
from base_de_donnees import BaseDeDonnees
from mot import Mot
from revision_mot import RevisionMot
import json
from pathlib import Path


app = Flask(__name__)

DATA_PATH = Path(__file__).parent / 'static' / 'test' / 'fake_bd.json'
with open(DATA_PATH, encoding='utf-8') as f:
    WORDS = json.load(f)
 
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


@app.route('/research')
def research():
    q      = request.args.get('q', '').strip().lower()
    offset = int(request.args.get('offset', 0))
    limit  = 10

    results = []
    has_more = False

    if q:
        bd = BaseDeDonnees()
        all_apercus = bd.obtenir_apercu_mots()
        filtered = [
            (m, t) for m, t in all_apercus
            if m.lower().startswith(q)
        ]
        total = len(filtered)
        page = filtered[offset:offset + limit]
        results = [{"mot": m, "type_mot": t} for m, t in page]
        has_more = (offset + limit) < total

    return render_template('recherche.html',
                           query=q,
                           results=results,
                           offset=offset,
                           has_more=has_more)

@app.route('/login')
def login():

    session["authentification"] = {
        "id_utilisateur": 1,
        "authentifie": True
    }

    return app.redirect('/')

@app.route('/learn/list/<int:id_liste>')
def learn_list(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    
    return render_template('list_learning.html', id_liste=id_liste)

@app.route('/list/<int:id_liste>/data', methods=['GET'])
def get_list_data(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    bd = BaseDeDonnees()
    liste_mots = []
    liste_mots.append(bd.obtenir_mot("manger", "verb"))
    liste_mots.append(bd.obtenir_mot("boire", "verb"))
    liste_mots.append(bd.obtenir_mot("avancer", "verb"))
    return jsonify([mot.convertir_vers_dictionnaire() for mot in liste_mots])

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





#@app.errorhandler(400)
#def bad_request_error(e):
#    return render_template("400.html"), 400

@app.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)
