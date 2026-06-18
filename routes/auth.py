from flask import Blueprint, redirect, request, session, url_for, current_app
from services.docusign import get_auth_url, exchange_code_for_token, get_userinfo
from config import Config
import secrets

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.route("/login")
def login():
    if Config.DEMO_MODE:
        session["ds_demo_mode"] = True
        session["ds_user_name"] = "Corey Washington (Demo)"
        session["ds_user_email"] = "demo@stateportal.gov"
        return redirect(url_for("dashboard.index"))

    state = secrets.token_urlsafe(16)
    session["oauth_state"] = state
    return redirect(get_auth_url(state))


@bp.route("/callback")
def callback():
    error = request.args.get("error")
    if error:
        return f"OAuth error: {error}", 400

    code = request.args.get("code")
    if not code:
        return "Missing authorization code", 400

    try:
        token_data = exchange_code_for_token(code)
        access_token = token_data["access_token"]
        session["ds_access_token"] = access_token
        session["ds_refresh_token"] = token_data.get("refresh_token", "")

        user_info = get_userinfo(access_token)
        session["ds_user_name"] = user_info.get("name", "User")
        session["ds_user_email"] = user_info.get("email", "")
        session["ds_account_id"] = Config.DS_ACCOUNT_ID
    except Exception as e:
        return f"Authentication failed: {e}", 500

    return redirect(url_for("dashboard.index"))


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.landing"))
