from flask import Blueprint, flash, render_template, request, jsonify, session, redirect, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_listes_mots as rq_listes_mots
from urllib.parse import unquote
from . import exporter_liste as el
import json

api_liste_mots_bp = Blueprint('api_liste_mots', __name__, url_prefix="/api/list")

@api_liste_mots_bp.route('/<int:list_id>')
def liste(list_id):
    """
    Detail stub for a single list.
    """
    return f"Page de détails pour la liste #{list_id}"

@api_liste_mots_bp.route('/create_new', methods=['POST'])
def creer_nouvelle_liste():
    donnees = request.get_json()
    nom_liste = donnees.get("nom_liste")
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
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

@api_liste_mots_bp.route('/remove_selected', methods=['POST'])
def supprimer_listes_choisies():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    for id_liste in request.form.getlist("liste-selection"):
        try:
            id_liste = int(id_liste)
        except ValueError:
            continue

        connexion_bd = obtenir_bd()
        if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, id_utilisateur):
            rq_listes_mots.supprimer_liste_mots(connexion_bd, id_utilisateur, id_liste)
    return redirect(url_for('liste_mots.manager_listes'))

@api_liste_mots_bp.route('/delete/<int:liste_id>', methods=['GET', 'POST'])
def supprimer_liste(liste_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    id_utilisateur = 1
    connexion_bd = obtenir_bd()
    if not rq_listes_mots.utilisateur_possede_liste(connexion_bd, liste_id, id_utilisateur):
        chaine = f'You do not own this list'
        flash(chaine)
        return redirect(url_for('liste_mots.afficher_tableau_listes'))

    if request.method == 'POST':
        chaine = ""
        if rq_listes_mots.supprimer_liste_mots(connexion_bd, id_utilisateur, liste_id):
            chaine = f'List has successfully been removed'
        else:
            chaine = f'An error has occurred while removing the list'
        flash(chaine)
        return redirect(url_for('liste_mots.afficher_tableau_listes'))
    else: # get
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, liste_id)
        return render_template('supprimer_liste.html', liste=liste)

@api_liste_mots_bp.route('/copy', methods=['POST'])
def copier_liste():
    # Check Authentification
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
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

@api_liste_mots_bp.route('/process_word_add/<mot>/<type_mot>', methods=['POST'])
def traiter_ajout_mot(mot, type_mot):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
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
    return redirect(url_for('liste_mots.afficher_tableau_listes'))

@api_liste_mots_bp.route('/remove_words/<int:id_liste>', methods=['POST'])
def retirer_mots(id_liste):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    for val in request.form.getlist("mots-selection"):
        mot, type = val.split("|")
        mot = unquote(mot)
        type = unquote(type)
        connexion_bd = obtenir_bd()
        rq_listes_mots.supprimer_mot_liste(connexion_bd, mot, type, id_liste)
    return redirect(url_for('liste_mots.gerer_liste', liste_id=id_liste))

@api_liste_mots_bp.route('/<int:id_liste>/get_data', methods=['GET'])
def obtenir_donnees_liste(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

    connexion_bd = obtenir_bd()

    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, authentification.get("id_utilisateur")):
        liste_mots = rq_listes_mots.obtenir_liste_complete(connexion_bd, id_liste)
        return jsonify([mot.convertir_vers_dictionnaire() for mot in liste_mots.mots])
    else:
        return redirect(url_for('main.home'))


@api_liste_mots_bp.route('/export', methods=['POST'])
def exporter_liste():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    donnees = request.get_json()
    liste_id = donnees.get("id")
    format_export = donnees.get("format")

    formats_valides = ["csv", "json", "txt"]

    try:
        liste_id = int(liste_id)
    except (ValueError, TypeError) as e:
        return jsonify({valide: False, message: "Invalid id"}), 400
    if format_export not in formats_valides:
        return jsonify({valide: False, message: "Invalid format"}), 400
    if not rq_listes_mots.utilisateur_possede_liste(connexion_bd, liste_id, id_utilisateur):
        # Message trop explicite?
        return jsonify({valide: False, message: "Cannot export a list you dont own"}), 403
    liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, liste_id)

    if format_export == "csv":
        return el.exporter_csv(liste);
    elif format_export == "json":
        return el.exporter_json(liste);
    else:
        return el.exporter_txt(liste);


@api_liste_mots_bp.route('/import', methods=['POST'])
def importer_liste():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('main.login'))
    id_utilisateur = authentification.get("id_utilisateur")

    if 'fichier' not in request.files:
        return jsonify({
            'valide': False,
            'message': 'Please choose a file.'}), 400

    fichier = request.files['fichier']
    if fichier.filename == '':
        return jsonify({'message': 'Error: filename is empty.'}), 400
    
    # The function only work for json files
    try:
        contenu = fichier.read().decode('utf-8')
        data = json.loads(contenu)

        if isinstance(data, dict) and "mots" in data:
            mots = data.get("mots", [])
            nom_liste = data.get("title", "Sans nom")
            connexion_bd = obtenir_bd()
            id_liste = rq_listes_mots.creer_liste_mots(connexion_bd, id_utilisateur, nom_liste)
            if id_liste == -2:
                return jsonify({
                    "message": "You already have a list with this name.",
                    "valide": False
                }), 409
            if id_liste == -1:
                return jsonify({
                    "message": "An error occurred while creating the list.",
                    "valide": False
                }), 500
            for mot in mots:
                mot_string = mot.get("mot", "")
                type_mot = mot.get("type_mot", "")
                rq_listes_mots.ajouter_mot_liste(connexion_bd, mot_string.lower(), type_mot.lower(), id_liste)
            return jsonify({
                'valide': True,
                'message': f'List \"{nom_liste}\" successfully imported.'
            })

    except Exception as e:
        return jsonify({'message': f'Erreur while reading your file : {str(e)}'}), 500
