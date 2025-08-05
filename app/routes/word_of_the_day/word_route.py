from flask import Blueprint, redirect
from datetime import date
from database.base_de_donnees import obtenir_bd

wotd_bp = Blueprint("word_of_the_day", __name__, url_prefix="/mot_du_jour")

def obtenir_mot_du_jour(connexion):
    curseur = connexion.cursor()
    curseur.execute("""
        SELECT mot_francais, type_mot
        FROM mot_du_jour
        WHERE date_assignation = %s
    """, (date.today(),))
    return curseur.fetchone()

@wotd_bp.route("/")
def afficher_mot_du_jour():
    connexion = obtenir_bd()
    mot = obtenir_mot_du_jour(connexion)

    if not mot:
        return "Erreur : Aucun mot du jour assigné pour aujourd’hui.", 404

    mot_fr, type_mot = mot
    return redirect(f"/research/word_definition?word={mot_fr}&type={type_mot}&wotd=1")
