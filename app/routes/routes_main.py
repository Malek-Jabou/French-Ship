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

@main_bp.route('/tableau_listes')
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

    connexion_bd = obtenir_bd()
    lists_for_tab = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)

    return render_template(
        'tableau_listes.html',
        active_tab=tab,
        counts=counts,
        lists=lists_for_tab
    )

@main_bp.route('/liste/<int:list_id>')
def liste(list_id):
    """
    Detail stub for a single list.
    """
    return f"Page de détails pour la liste #{list_id}"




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

@main_bp.route('/login')
def login():

    session["authentification"] = {
        "id_utilisateur": 2,
        "authentifie": True
    }

    return redirect('/')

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





@main_bp.route('/bd/ajouter_liste', methods=['POST'])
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
    connexion_bd = obtenir_bd()
    resultat = rq_listes_mots.creer_liste_mots(connexion_bd, id_utilisateur, nom_liste)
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


@main_bp.route('/ajouter_liste', methods=['GET'])
def ajouter_liste():
    authentification = session.get("authentification")
    if not session.get('authentification'):
        return redirect('/login')
    return render_template("ajouter_liste.html")

@main_bp.route('/ajouter_mot_liste/<mot>/<type_mot>', methods=['GET'])
def ajouter_mot_liste(mot, type_mot):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    mot = unquote(mot)
    type_mot = unquote(type_mot)
    resultat = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    return render_template("ajouter_mot_liste.html", mot=mot, type_mot=type_mot, lists=resultat)

def possede_liste(listes_utilisateur, id_utilisateur, list_id):
    possede_liste = False
    for list in listes_utilisateur:
        if list.id == list_id:
            possede_liste = True
            break
    return possede_liste

@main_bp.route('/traiter_ajout_mot/<mot>/<type_mot>', methods=['POST'])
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
        connexion_bd = obtenir_bd()
        
        if not rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, id_utilisateur):
            continue
        if rq_listes_mots.ajouter_mot_liste(connexion_bd, mot.lower(), type_mot.lower(), id_liste):
            i += 1
    chaine = f'Le mot {mot} a été ajouté avec succès dans {i} listes'
    flash(chaine, "success")
    return redirect('/tableau_listes')

@main_bp.route('/consulter_liste/<int:list_id>', methods=['GET'])
def consulter_liste(list_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, list_id, id_utilisateur):
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, list_id)
        return render_template('consulter_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')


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

@main_bp.route('/gerer_liste/<int:liste_id>', methods=['GET'])
def gerer_liste(liste_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, liste_id, id_utilisateur):
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, liste_id)
        return render_template('gerer_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')


@main_bp.route('/supprimer_liste/<int:liste_id>', methods=['GET', 'POST'])
def supprimer_liste(liste_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    id_utilisateur = 1
    connexion_bd = obtenir_bd()
    if not rq_listes_mots.utilisateur_possede_liste(connexion_bd, liste_id, id_utilisateur):
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect('/tableau_listes')

    if request.method == 'POST':
        chaine = ""
        if rq_listes_mots.supprimer_liste_mots(connexion_bd, id_utilisateur, liste_id):
            chaine = f'La liste a bien été supprimée'
        else:
            chaine = f'Une erreur est survenue lors de la suppression de la liste de mot'
        flash(chaine)
        return redirect('/tableau_listes')
    else: # get
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, liste_id)
        return render_template('supprimer_liste.html', liste=liste)


@main_bp.route('/retirer_mots/<int:id_liste>', methods=['POST'])
def retirer_mots(id_liste):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    for val in request.form.getlist("mots-selection"):
        mot, type = val.split("|")
        mot = unquote(mot)
        type = unquote(type)
        connexion_bd = obtenir_bd()
        rq_listes_mots.supprimer_mot_liste(connexion_bd, mot, type, id_liste)
    return redirect(f'/gerer_liste/{id_liste}')


@main_bp.route('/manager_listes')
def manager_listes():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
             return redirect('/login')
    id_utilisateur = authentification.get("id_utilisateur")
    tab = request.args.get('tab', 'personal')
    connexion_bd = obtenir_bd()
    lists_for_tab = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    return render_template(
        'manager_listes.html',
        lists=lists_for_tab
    )


@main_bp.route('/retirer_listes', methods=['POST'])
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

        connexion_bd = obtenir_bd()
        if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, id_utilisateur):
            rq_listes_mots.supprimer_liste_mots(connexion_bd, id_utilisateur, id_liste)
    return redirect('/manager_listes')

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

@main_bp.route('/copier_liste/<int:list_id>')
def copier_liste(list_id):
    # verifier que la liste soit publique
    # Si pas public, ...
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect('/login')
    connexion_bd = obtenir_bd()
    list = rq_listes_mots.obtenir_liste_complete(connexion_bd, list_id)
    return render_template('copier_liste.html', liste=list)


@main_bp.route('/bd/copier_liste', methods=['POST'])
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
    connexion_bd = obtenir_bd()
    id_nouvelle_liste = rq_listes_mots.creer_liste_mots(connexion_bd, id_utilisateur, title)
    if (id_nouvelle_liste == -1):
        return jsonify({"valide": False, "message": "Error while creating a new list"}), 500
    # obtenir les mots de la liste a copier
    liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, id_liste_a_copier)
    resultat = rq_listes_mots.copier_liste_mots(connexion_bd, id_nouvelle_liste, liste.mots)
    if not resultat:
        # retirer la liste qui a été créer
        rq_listes_mots.supprimer_liste_mots(connexion_bd, id_utilisateur, id_nouvelle_liste)
        return jsonify({"valide": False, "message": "Error while copying the words in your list"}), 500
    return jsonify({"valide": True, "message": "The list has been copied successfully"}), 200


@main_bp.errorhandler(400)
def bad_request_error(e):
    return render_template("400.html"), 400

@main_bp.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500