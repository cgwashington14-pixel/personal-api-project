from flask import Blueprint, render_template, redirect, url_for, jsonify
from services.docusign import is_authenticated, get_envelopes, get_envelope_stats
from config import Config

bp = Blueprint("reports", __name__, url_prefix="/reports")


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))
    stats = get_envelope_stats()
    envelopes = get_envelopes(count=50)
    return render_template("reports.html", stats=stats, envelopes=envelopes, config=Config)


@bp.route("/api/stats")
def api_stats():
    if not is_authenticated():
        return jsonify({"error": "Not authenticated"}), 401
    return jsonify(get_envelope_stats())
