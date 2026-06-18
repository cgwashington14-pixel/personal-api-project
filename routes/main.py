from flask import Blueprint, render_template
from services.docusign import is_authenticated
from config import Config

bp = Blueprint("main", __name__)


@bp.route("/")
def landing():
    return render_template("landing.html", authenticated=is_authenticated(), config=Config)
