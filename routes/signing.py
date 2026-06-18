from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from services.docusign import (
    is_authenticated, create_embedded_envelope, get_recipient_view_url
)
from config import Config
import uuid

bp = Blueprint("signing", __name__, url_prefix="/signing")


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))
    return render_template("signing.html", templates=Config.TEMPLATES, config=Config)


@bp.route("/initiate", methods=["POST"])
def initiate():
    if not is_authenticated():
        return jsonify({"error": "Not authenticated"}), 401

    template_key = request.form.get("template_key")
    signer_name  = request.form.get("signer_name", "").strip()
    signer_email = request.form.get("signer_email", "").strip()

    if not all([template_key, signer_name, signer_email]):
        return jsonify({"error": "All fields are required"}), 400

    tmpl = Config.TEMPLATES.get(template_key)
    if not tmpl:
        return jsonify({"error": "Unknown template"}), 400

    client_user_id = str(uuid.uuid4())[:8]
    session["signing_client_user_id"] = client_user_id
    session["signing_name"]  = signer_name
    session["signing_email"] = signer_email

    if Config.DEMO_MODE:
        return jsonify({"demo": True, "template": tmpl["name"]})

    envelope, err = create_embedded_envelope(
        template_id=tmpl["id"],
        role_name=tmpl["role"],
        signer_name=signer_name,
        signer_email=signer_email,
        client_user_id=client_user_id,
    )
    if err:
        return jsonify({"error": f"Could not create envelope: {err}"}), 500

    envelope_id = envelope.get("envelopeId")
    session["signing_envelope_id"] = envelope_id

    return_url = url_for("signing.complete", _external=True)
    signing_url, err2 = get_recipient_view_url(
        envelope_id=envelope_id,
        signer_name=signer_name,
        signer_email=signer_email,
        client_user_id=client_user_id,
        return_url=return_url,
    )
    if err2:
        return jsonify({"error": f"Could not get signing URL: {err2}"}), 500

    return jsonify({"signing_url": signing_url, "envelope_id": envelope_id})


@bp.route("/complete")
def complete():
    event = request.args.get("event", "")
    envelope_id = session.get("signing_envelope_id", "")
    return render_template("signing_complete.html", event=event, envelope_id=envelope_id)
