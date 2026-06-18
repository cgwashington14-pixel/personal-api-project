from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from services.docusign import is_authenticated, get_templates, send_template_to_recipient
from config import Config

bp = Blueprint("templates", __name__, url_prefix="/templates")


@bp.route("/")
def index():
    if not is_authenticated():
        return redirect(url_for("main.landing"))
    templates = get_templates()
    return render_template("templates.html", templates=templates, config=Config,
                           template_meta=Config.TEMPLATES)


@bp.route("/send", methods=["POST"])
def send():
    if not is_authenticated():
        return jsonify({"error": "Not authenticated"}), 401

    template_key  = request.form.get("template_key")
    signer_name   = request.form.get("signer_name", "").strip()
    signer_email  = request.form.get("signer_email", "").strip()

    if not all([template_key, signer_name, signer_email]):
        return jsonify({"error": "All fields are required"}), 400

    tmpl = Config.TEMPLATES.get(template_key)
    if not tmpl:
        return jsonify({"error": "Unknown template"}), 400

    if Config.DEMO_MODE:
        return jsonify({
            "success": True,
            "demo": True,
            "message": f"[Demo] Envelope for '{tmpl['name']}' would be sent to {signer_email}.",
            "subject": f"{tmpl['name']} — Signature Required",
        })

    result, err = send_template_to_recipient(
        template_id=tmpl["id"],
        role_name=tmpl["role"],
        signer_name=signer_name,
        signer_email=signer_email,
    )
    if err:
        return jsonify({"error": f"Failed to send: {err}"}), 500

    return jsonify({
        "success": True,
        "envelope_id": result.get("envelopeId"),
        "status": result.get("status"),
        "message": f"Envelope sent to {signer_email} for signing.",
    })
