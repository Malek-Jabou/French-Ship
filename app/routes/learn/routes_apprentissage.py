from flask import Blueprint, render_template, redirect, session, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_revision_mots as rq_revision_mots

apprentissage_bp = Blueprint('apprentissage', __name__, url_prefix="/learn")

@apprentissage_bp.route('', methods=['GET'])
def afficher_section_apprendre():
    return render_template('section_apprendre.html')

@apprentissage_bp.route('/french_exercices', methods=['GET'])
def effectuer_exercices():
    return render_template("exercices_fr.html")

@apprentissage_bp.route('list/<int:id_liste>')
def apprendre_liste(id_liste):

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

    connexion_bd = obtenir_bd()

    if rq_listes_mots.utilisateur_possede_liste(connexion_bd, id_liste, authentification.get("id_utilisateur")):
        liste_contient_mots = rq_listes_mots.liste_contient_mots(connexion_bd, id_liste)
        return render_template('list_learning.html', id_liste=id_liste, liste_contient_mots=liste_contient_mots)
    else:
        return redirect(url_for('main.home'))
    
@apprentissage_bp.route('review_words_seen')
def reviser_mots_appris():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

    connexion_bd = obtenir_bd()
    pret_pour_revision = rq_revision_mots.existe_pret_a_reviser(connexion_bd, authentification.get("id_utilisateur"))

    return render_template("word_reviews.html", pret_pour_revision=pret_pour_revision)
