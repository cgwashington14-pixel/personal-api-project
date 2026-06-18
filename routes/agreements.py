from flask import Blueprint, render_template, redirect, url_for, jsonify
from services.docusign import is_authenticated, get_agreements
from config import Config

bp = Blueprint("agreements", __name__, url_prefix="/agreements")


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))
    agreements, is_demo_fallback = get_agreements(limit=25)
    return render_template("agreements.html", agreements=agreements,
                           is_demo_fallback=is_demo_fallback, config=Config)


@bp.route("/api")
def api():
    if not is_authenticated():
        return jsonify({"error": "Not authenticated"}), 401
    agreements, is_demo_fallback = get_agreements(limit=50)
    return jsonify({"agreements": agreements, "demo_fallback": is_demo_fallback})
