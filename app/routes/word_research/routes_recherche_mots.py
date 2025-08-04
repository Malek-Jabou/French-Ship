from flask import Blueprint, render_template, request
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_mots as rq_mots
import math
from datetime import date

recherche_mot_bp = Blueprint('recherche_mot', __name__, url_prefix="/research")

@recherche_mot_bp.route('')
def afficher_recherche():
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
    pages        = _make_pagination(current_page, total_pages)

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


@recherche_mot_bp.route('/word_definition')
def afficher_definition_mot():
    mot = request.args.get('word', '').strip()
    type_mot = request.args.get('type', '').strip()
    is_word_of_the_day = request.args.get('wotd') == '1'

    if not mot or not type_mot:
        return render_template(
            'word_definition.html',
            word=mot,
            type_mot=type_mot,
            definition_obj=None,
            is_word_of_the_day=is_word_of_the_day
        )

    connexion_bd = obtenir_bd()

    curseur = connexion_bd.cursor()
    curseur.execute("""
        SELECT mot_francais, type_mot
        FROM mot_du_jour
        WHERE date_assignation = %s
    """, (date.today(),))
    mot_du_jour = curseur.fetchone()
    if mot_du_jour and mot == mot_du_jour[0] and type_mot == mot_du_jour[1]:
        is_word_of_the_day = True

    mot_obj = rq_mots.obtenir_mot_complet(connexion_bd, mot, type_mot)

    return render_template(
        'word_definition.html',
        word=mot,
        type_mot=type_mot,
        definition_obj=mot_obj,
        is_word_of_the_day=is_word_of_the_day
    )


def _make_pagination(current_page, total_pages, window=2):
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