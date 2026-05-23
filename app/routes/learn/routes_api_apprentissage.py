from flask import Blueprint, redirect, session, request, jsonify, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_revision_mots as rq_revision_mots
from domain.mot import Mot
from domain.revision_mot import RevisionMot

api_apprentissage_bp = Blueprint('api_apprentissage', __name__, url_prefix="/api/learn")

@api_apprentissage_bp.route('/submit_new_word_learned', methods=['POST'])
def envoyer_nouveau_mot_appris():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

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

@api_apprentissage_bp.route('/get_word_review_data', methods=['GET'])
def obtenir_donnees_mots_revision():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

    connexion_bd = obtenir_bd()
    mots_a_reviser = rq_revision_mots.obtenir_mots_a_reviser(connexion_bd, authentification.get("id_utilisateur"))

    return jsonify([revision_mot.convertir_vers_dictionnaire() for revision_mot in mots_a_reviser])

@api_apprentissage_bp.route('/submit_self_review', methods=['POST'])
def envoyer_autoevaluation_mot():

    authentification = session.get("authentification")

    if not authentification or not authentification.get("id_utilisateur") or not authentification.get("authentifie"):
        return redirect(url_for('authentification.se_connecter'))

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