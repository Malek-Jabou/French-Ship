import random
from flask import Blueprint, render_template, jsonify, session, redirect

main_bp = Blueprint('main', __name__, static_folder="static", 
                       template_folder= "templates")

@main_bp.route("/")
def home():
    return render_template("index.html")

@main_bp.route('/login')
def login():

    session["authentification"] = {
        "id_utilisateur": 2,
        "authentifie": True
    }

    return redirect('/')



@main_bp.route("/load_sentences")
def load_sentences():
    sample_exercices = random.sample(sentences, 5)
    questions = []
    for sentence, choices, correct in sample_exercices:
        questions.append({
            "sentence": sentence,
            "choices": choices,
            "correct": correct
        })
    return jsonify(questions)

#@main_bp.errorhandler(400)
#def bad_request_error(e):
#    return render_template("400.html"), 400

@main_bp.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

#@app.errorhandler(500)
#def internal_error(e):
#    return render_template("500.html"), 500