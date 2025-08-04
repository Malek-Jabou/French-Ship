from flask import Blueprint, render_template, redirect, session, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_profil as rq_profil
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_revision_mots as rq_revision_mots

profil_bp = Blueprint('profil', __name__, url_prefix="/profile")

@profil_bp.route('')
def afficher_profil_utilisateur():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    est_utilisateur = True
    connexion_bd = obtenir_bd()
    id_utilisateur = authentification.get("id_utilisateur")
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect(url_for('main.home')) # Previent si le cookie possède un id_user invalide
    # TODO Obtenir listes publiques
    lists = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    mots_decouverts = rq_revision_mots.obtenir_nombre_mot_revise(connexion_bd, id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)


@profil_bp.route('/<id_utilisateur>')
def afficher_profil_quelconque(id_utilisateur):
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    est_utilisateur = int(authentification.get("id_utilisateur")) == int(id_utilisateur)
    connexion_bd = obtenir_bd()
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect(url_for('main.home')) # Previent si le cookie possède un id_user invalide
    # TODO Obtenir listes publiques
    lists = rq_listes_mots.obtenir_listes_mot_utilisateur(connexion_bd, id_utilisateur)
    mots_decouverts = rq_revision_mots.obtenir_nombre_mot_revise(connexion_bd, id_utilisateur)
    return render_template('profil.html', profil=profil, est_utilisateur=est_utilisateur, lists=lists, discovered_words=mots_decouverts)

@profil_bp.route('/manage_account')
def gerer_profil():
    authentification = session.get("authentification")
    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))
    id_utilisateur = authentification.get("id_utilisateur")
    connexion_bd = obtenir_bd()
    profil = rq_profil.obtenir_profil(connexion_bd, id_utilisateur)
    if profil == None:
        return redirect(url_for('main.home')) # Previent si le cookie possède un id_user invalide
    return render_template('manage_account.html', profil=profil, id_utilisateur=id_utilisateur)