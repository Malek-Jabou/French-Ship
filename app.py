from flask import Flask, render_template, request, jsonify, g
import psycopg2
import json
from pathlib import Path


app = Flask(__name__)

DATA_PATH = Path(__file__).parent / 'static' / 'test' / 'fake_bd.json'
with open(DATA_PATH, encoding='utf-8') as f:
    WORDS = json.load(f)

VALID_WORDS = {"apple", "banana", "cat", "dog", "elephant", "flask", "python", "keyboard", "mouse", "tree"} # TODO replace with the data base of words

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/5_letter_rush")
def letter_rush():
    return render_template("5_letter_rush.html")

@app.route("/Crossword")
def crossword():
    return render_template("crossword.html")

@app.route("/frenzy")
def frenzy():
    return render_template("frenzy.html")

@app.route("/memory_shuffle")
def memory_shuffle():
    return render_template("memory_shuffle.html")

@app.route('/word_definition')
def word_definition():
    word = request.args.get('word', '').strip()

    # cherche le mot dans la liste
    definition_obj = next(
        (item for item in WORDS if item['mot'].lower() == word.lower()),
        None
    )

    return render_template(
        'word_definition.html',
        word=word,
        definition_obj=definition_obj or {}
    )

@app.route('/wordle')
def wordle():
    return render_template('wordle.html')


@app.route('/research')
def research():
    q = request.args.get('q', '').strip().lower()
    results = []
    if q:
        results = [
          item for item in WORDS
          if item['mot'].lower().startswith(q)
        ]
    return render_template('recherche.html', query=q, results=results)


@app.route("/research", methods=["POST"])
def research_post():
    query = request.form.get("query") # TODO complete

@app.route('/speed_game')
def speed_game():
    return render_template('jeu_vitesse.html')

@app.route('/submit_words', methods=['POST'])
def submit_words():
    data = request.get_json()
    mot_recus = data.get('words', [])
    mots_valides = []
    
    for w in mot_recus:
        w_clean = w.strip().lower()
        if w_clean in VALID_WORDS:
            mots_valides.append(w_clean)

    nb_mot = len(mots_valides)

    return jsonify({
        'message': f"You submitted {nb_mot} valid word(s)!",
        'valid_words': mots_valides
    })

"""
def get_db():
    if 'db' not in g:
        #g.db = psycopg2.connect(**DB_CONFIG)
   # return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

"""


@app.errorhandler(400)
def bad_request_error(e):
    return render_template("400.html"), 400

@app.errorhandler(404)
def not_found_error(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)
