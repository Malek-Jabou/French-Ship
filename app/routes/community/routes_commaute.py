from flask import Blueprint, render_template

community_bp: Blueprint = Blueprint(
    'communaute', __name__,
    url_prefix="/community"
)

@community_bp.route('/')
def community():
    return render_template("community.html")
