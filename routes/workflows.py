from flask import Blueprint, render_template, redirect, url_for, jsonify, request
from services.docusign import is_authenticated, get_workflows
from config import Config

bp = Blueprint("workflows", __name__, url_prefix="/workflows")


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))
    workflows, is_demo_fallback = get_workflows()
    return render_template("workflows.html", workflows=workflows,
                           is_demo_fallback=is_demo_fallback, config=Config)
