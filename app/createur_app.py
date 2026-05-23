from flask import Flask
from flask_session import Session
from app.routes.community.routes_commaute import community_bp
from app.routes.games.routes_jeux import jeux_fr_bp
from app.routes.games.routes_api_jeux import api_jeux_fr_bp
from app.routes.word_lists.routes_listes import liste_mots_bp
from app.routes.word_lists.routes_api_listes import api_liste_mots_bp
from app.routes.word_research.routes_recherche_mots import recherche_mot_bp
from app.routes.word_research.routes_api_recherche_mots import api_recherche_mot_bp
from app.routes.learn.routes_apprentissage import apprentissage_bp
from app.routes.learn.routes_api_apprentissage import api_apprentissage_bp
from app.routes.user_profile.routes_profil import profil_bp
from app.routes.user_profile.routes_api_profil import api_profil_bp
from app.routes.authentification.routes_auth import auth_bp
from app.routes.authentification.routes_api_auth import api_auth_bp
from app.routes.routes_main import main_bp
from app.routes.word_of_the_day.word_route import wotd_bp
from database.base_de_donnees import fermer_connexion_bd

def creer_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "Mon-bide-est-remplit-de-joie"
    app.config["SESSION_TYPE"] = "filesystem"
    Session(app)

    app.register_blueprint(community_bp)
    app.register_blueprint(jeux_fr_bp)
    app.register_blueprint(api_jeux_fr_bp)
    app.register_blueprint(liste_mots_bp)
    app.register_blueprint(api_liste_mots_bp)
    app.register_blueprint(recherche_mot_bp)
    app.register_blueprint(api_recherche_mot_bp)
    app.register_blueprint(apprentissage_bp)
    app.register_blueprint(api_apprentissage_bp)
    app.register_blueprint(profil_bp)
    app.register_blueprint(api_profil_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_auth_bp)
    app.register_blueprint(wotd_bp)
    app.register_blueprint(main_bp)
    app.teardown_appcontext(fermer_connexion_bd)
    
    return app