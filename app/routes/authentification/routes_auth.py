from flask import Blueprint, render_template

auth_bp = Blueprint('authentification', __name__)

@auth_bp.route('/login')
def se_connecter():
    return render_template("login.html", authentification_erronnee=False)

@auth_bp.route('/register_account')
def se_creer_un_compte():
    return render_template("register_account.html", creation_erronnee=False)