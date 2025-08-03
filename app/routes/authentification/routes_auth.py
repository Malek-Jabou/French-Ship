from flask import Blueprint, render_template, redirect, session, url_for
from database.base_de_donnees import obtenir_bd
import database.query_modules.requetes_profil as rq_profil
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_revision_mots as rq_revision_mots

auth_bp = Blueprint('authentification', __name__)

@auth_bp.route('/login')
def se_connecter():
    return render_template("login.html", authentification_erronnee=False)