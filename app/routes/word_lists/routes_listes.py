from flask import Blueprint, flash, render_template, request, session, redirect, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_listes_mots as rq_listes_mots
from urllib.parse import unquote

liste_mots_bp = Blueprint('liste_mots', __name__, url_prefix="/list")


@liste_mots_bp.route('/show_all')
def afficher_tableau_listes():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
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


@liste_mots_bp.route('/show/<int:list_id>', methods=['GET'])
def consulter_liste(list_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, list_id, id_utilisateur):
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, list_id)
        return render_template('consulter_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect(url_for('liste_mots.afficher_tableau_listes'))


@liste_mots_bp.route('/manage_all')
def manager_listes():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    tab = request.args.get('tab', 'personal')
    connexion_bd = obtenir_bd()
    lists_for_tab = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    return render_template(
        'manager_listes.html',
        lists=lists_for_tab
    )


@liste_mots_bp.route('/manage/<int:liste_id>', methods=['GET'])
def gerer_liste(liste_id):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, liste_id, id_utilisateur):
        liste = rq_listes_mots.obtenir_liste_complete(connexion_bd, liste_id)
        return render_template('gerer_liste.html', liste=liste)
    else:
        chaine = f'La liste demandée ne vous appartient pas'
        flash(chaine)
        return redirect(url_for('liste_mots.afficher_tableau_listes'))


@liste_mots_bp.route('/create_new', methods=['GET'])
def creer_liste():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    return render_template("ajouter_liste.html")


@liste_mots_bp.route('/copy/<int:list_id>')
def copier_liste(list_id):
    # verifier que la liste soit publique
    # Si pas public, ...
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    connexion_bd = obtenir_bd()
    list = rq_listes_mots.obtenir_liste_complete(connexion_bd, list_id)
    return render_template('copier_liste.html', liste=list)


@liste_mots_bp.route('/add_word/<mot>/<type_mot>', methods=['GET'])
def ajouter_mot_liste(mot, type_mot):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    mot = unquote(mot)
    type_mot = unquote(type_mot)
    resultat = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    return render_template("ajouter_mot_liste.html", mot=mot, type_mot=type_mot, lists=resultat)