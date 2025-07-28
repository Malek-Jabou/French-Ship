import random
from flask import Blueprint, flash, render_template, request, jsonify, session, redirect
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_mots as rq_mots
import database.query_modules.requetes_revision_mots as rq_revision_mots
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_profil as rq_profil
from domain.mot import Mot
from domain.revision_mot import RevisionMot
from domain.profil import Profil
import math
from urllib.parse import unquote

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

@main_bp.route('/word_definition')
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

    connexion_bd = obtenir_bd()
    mot_obj = rq_mots.obtenir_mot_complet(connexion_bd, mot, type_mot)
    return render_template(
        'word_definition.html',
        word=mot,
        type_mot = type_mot,
        definition_obj=mot_obj
    )

@main_bp.route('/suggest')
def suggest():
    connexion_bd = obtenir_bd()
    q = request.args.get('q', '').strip().lower()
    if not q:
        return jsonify([])

    results = rq_mots.obtenir_apercu_mots_recherche(connexion_bd, q)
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

@main_bp.route('/research')
def research():
    q            = request.args.get('q', '').strip().lower()
    offset       = int(request.args.get('offset', 0))
    limit        = 10
    results      = []
    total        = 0

    if q:
        connexion_bd = obtenir_bd()
        all_apercus = rq_mots.obtenir_apercu_mots(connexion_bd)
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


@main_bp.route('/learn/list/<int:id_liste>')
def learn_list(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    connexion_bd = obtenir_bd()

    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, authentification.get("id_utilisateur")):
        liste_contient_mots = rq_listes_mots.liste_contient_mots(connexion_bd, id_liste)
        return render_template('list_learning.html', id_liste=id_liste, liste_contient_mots=liste_contient_mots)
    else:
        return redirect('/')

@main_bp.route('/list/<int:id_liste>/data', methods=['GET'])
def get_list_data(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    connexion_bd = obtenir_bd()

    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, authentification.get("id_utilisateur")):
        liste_mots = rq_listes_mots.obtenir_liste_complete(connexion_bd, id_liste)
        return jsonify([mot.convertir_vers_dictionnaire() for mot in liste_mots.mots])
    else:
        return redirect('/')

@main_bp.route('/learn/list/submit_new_word_learned', methods=['POST'])
def submit_new_word_learned():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    donnees_mot_appris = request.get_json()

    connexion_bd = obtenir_bd()

    if donnees_mot_appris:
        mot_recu = Mot(
            donnees_mot_appris["mot"], donnees_mot_appris["type_mot"],
            set(donnees_mot_appris["traductions"]), set(donnees_mot_appris["synonymes"]),
            set(donnees_mot_appris["antonymes"]), set(donnees_mot_appris["exemples_phrase"])
        )

        nouveau_mot_revision = RevisionMot(mot_recu)
        rq_revision_mots.ajouter_mot_pour_revision(connexion_bd, authentification.get("id_utilisateur"), nouveau_mot_revision)

        return jsonify({"status": "ok"})

    return jsonify({})

@main_bp.route('/learn/review_words_seen')
def review_words_seen():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    connexion_bd = obtenir_bd()
    pret_pour_revision = rq_revision_mots.existe_pret_a_reviser(connexion_bd, authentification.get("id_utilisateur"))

    return render_template("word_reviews.html", pret_pour_revision=pret_pour_revision)

@main_bp.route('/learn/review/data', methods=['GET'])
def get_word_reviews_data():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')

    connexion_bd = obtenir_bd()
    mots_a_reviser = rq_revision_mots.obtenir_mots_a_reviser(connexion_bd, authentification.get("id_utilisateur"))

    return jsonify([revision_mot.convertir_vers_dictionnaire() for revision_mot in mots_a_reviser])

@main_bp.route('/learn/review/submit_self_review', methods=['POST'])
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
        connexion_bd = obtenir_bd()
        rq_revision_mots.mettre_a_jour_mot_revision(connexion_bd, authentification.get("id_utilisateur"), prochaine_revision)

        return jsonify({"status": "ok"})

    return jsonify({})







@main_bp.route('/exercices_fr', methods=['GET'])
def exercices():
    return render_template("exercices_fr.html")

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

@main_bp.route('/section_apprendre', methods=['GET'])
def section_apprendre():
    return render_template('section_apprendre.html')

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