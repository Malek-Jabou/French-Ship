from flask import Blueprint, request, jsonify
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_mots as rq_mots

api_recherche_mot_bp = Blueprint('api_recherche_mot', __name__, url_prefix="/api/research")

@api_recherche_mot_bp.route('/suggest_words')
def suggerer_mots():
    connexion_bd = obtenir_bd()
    q = request.args.get('q', '').strip().lower()
    if not q:
        return jsonify([])

    results = rq_mots.obtenir_apercu_mots_recherche(connexion_bd, q)
    suggestions = [{"mot": m, "type_mot": t} for m, t in results]
    return jsonify(suggestions)