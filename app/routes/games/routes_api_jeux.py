from flask import Blueprint, request, jsonify, session, redirect, url_for
import random
import string
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_mots as rq_mots
import services.mot_en_folie as mot_en_folie

api_jeux_fr_bp = Blueprint('api_jeux_fr', __name__, url_prefix="/api/game")

@api_jeux_fr_bp.route('/five_letter_rush/submit_words', methods=['POST'])
def soumettre_mots_five_letter_rush():
    connexion_bd = obtenir_bd()
    liste_mots_autorises = rq_mots.obtenir_mots(connexion_bd)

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

@api_jeux_fr_bp.route('/five_letter_rush/get_letters', methods=['GET'])
def obtenir_lettres():
    letters = random.sample(string.ascii_lowercase, 5)
    return jsonify({'letters': letters})

@api_jeux_fr_bp.route('/word_frenzy/submit_try', methods=['POST'])
def soumettre_essai_mot_en_folie():

    if not session.get("word_frenzy"):
        return redirect(url_for("jeux_fr.jouer_mot_en_folie"))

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

@api_jeux_fr_bp.route('/word_frenzy/reset_game')
def reinitialiser_mot_en_folie():
    session.pop("word_frenzy", None)
    return redirect(url_for("jeux_fr.jouer_mot_en_folie"))

@api_jeux_fr_bp.route('/word_frenzy/get_state', methods=['GET'])
def obtenir_etat_mot_en_folie():
    if not session.get("word_frenzy"):
        return redirect(url_for("jeux_fr.jouer_mot_en_folie"))

    session_jeu = session.get("word_frenzy")

    return jsonify({
        "essais": session_jeu["essais"],
        "couleurs_essais": session_jeu["couleurs_essais"],
        "reussi": session_jeu["reussi"],
        "termine": session_jeu["termine"]
    })

@api_jeux_fr_bp.route('/word_frenzy/get_solution', methods=['GET'])
def obtenir_solution_mot_en_folie():

    session_jeu = session.get("word_frenzy")

    if not session_jeu or not session_jeu.get("termine"):
        return redirect(url_for("jeux_fr.jouer_mot_en_folie"))

    return jsonify({
        "solution": session_jeu.get("solution")
    })