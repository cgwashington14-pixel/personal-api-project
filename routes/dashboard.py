from flask import Blueprint, render_template, redirect, url_for, session
from services.docusign import is_authenticated, get_envelopes, get_envelope_stats
from config import Config

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def require_auth():
    if not is_authenticated():
        return redirect(url_for("main.landing"))


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))

    envelopes = get_envelopes(count=8)
    stats = get_envelope_stats()
    return render_template(
        "dashboard.html",
        envelopes=envelopes,
        stats=stats,
        config=Config,
        user_name=session.get("ds_user_name", "User"),
        user_email=session.get("ds_user_email", ""),
    )
