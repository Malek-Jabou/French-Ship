from flask import url_for
from app.routes.word_of_the_day.word_route import obtenir_mot_du_jour
from app.database.base_de_donnees import obtenir_bd

def generate_wotd_url():
    connexion = obtenir_bd()
    mot_du_jour = obtenir_mot_du_jour(connexion)
    if mot_du_jour:
        mot, type_mot = mot_du_jour
        return url_for('recherche_mot.afficher_definition_mot', word=mot, type=type_mot, wotd=1)

    return "#"
