import requests
from flask import session, current_app
from config import Config
import json
from datetime import datetime

DS_API = f"{Config.DS_BASE_URI}/restapi/v2.1/accounts/{Config.DS_ACCOUNT_ID}"


def _headers():
    token = session.get("ds_access_token")
    if not token:
        return None
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def is_authenticated():
    return bool(session.get("ds_access_token")) or Config.DEMO_MODE


# ─── Auth ─────────────────────────────────────────────────────────────────────

def get_auth_url(state=""):
    params = {
        "response_type": "code",
        "scope": Config.DS_SCOPES,
        "client_id": Config.DS_INTEGRATION_KEY,
        "redirect_uri": Config.DS_REDIRECT_URI,
        "state": state,
    }
    qs = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{Config.DS_AUTH_SERVER}/oauth/auth?{qs}"


def exchange_code_for_token(code):
    import base64
    credentials = f"{Config.DS_INTEGRATION_KEY}:{Config.DS_CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()
    resp = requests.post(
        f"{Config.DS_AUTH_SERVER}/oauth/token",
        headers={
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": Config.DS_REDIRECT_URI,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def get_userinfo(access_token):
    resp = requests.get(
        f"{Config.DS_AUTH_SERVER}/oauth/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


# ─── Envelopes ────────────────────────────────────────────────────────────────

def get_envelopes(from_date=None, status=None, count=20):
    if Config.DEMO_MODE:
        return _demo_envelopes()
    hdrs = _headers()
    if not hdrs:
        return []
    params = {"count": count, "order_by": "last_modified", "order": "desc"}
    if from_date:
        params["from_date"] = from_date
    else:
        params["from_date"] = "2024-01-01"
    if status:
        params["status"] = status
    resp = requests.get(f"{DS_API}/envelopes", headers=hdrs, params=params, timeout=15)
    if resp.status_code != 200:
        return []
    data = resp.json()
    return data.get("envelopes", [])


def get_envelope_detail(envelope_id):
    if Config.DEMO_MODE:
        return {}
    hdrs = _headers()
    if not hdrs:
        return {}
    resp = requests.get(f"{DS_API}/envelopes/{envelope_id}", headers=hdrs, timeout=15)
    if resp.status_code != 200:
        return {}
    return resp.json()


def create_embedded_envelope(template_id, role_name, signer_name, signer_email, client_user_id, extra_tabs=None):
    hdrs = _headers()
    if not hdrs:
        return None, "Not authenticated"

    template_role = {
        "email": signer_email,
        "name": signer_name,
        "roleName": role_name,
        "clientUserId": client_user_id,
    }
    if extra_tabs:
        template_role["tabs"] = extra_tabs

    body = {
        "templateId": template_id,
        "templateRoles": [template_role],
        "status": "sent",
    }
    resp = requests.post(f"{DS_API}/envelopes", headers=hdrs, json=body, timeout=15)
    if resp.status_code not in (200, 201):
        return None, resp.text
    return resp.json(), None


def get_recipient_view_url(envelope_id, signer_name, signer_email, client_user_id, return_url):
    hdrs = _headers()
    if not hdrs:
        return None, "Not authenticated"

    body = {
        "returnUrl": return_url,
        "authenticationMethod": "none",
        "email": signer_email,
        "userName": signer_name,
        "clientUserId": client_user_id,
    }
    resp = requests.post(
        f"{DS_API}/envelopes/{envelope_id}/views/recipient",
        headers=hdrs, json=body, timeout=15
    )
    if resp.status_code not in (200, 201):
        return None, resp.text
    return resp.json().get("url"), None


def get_templates():
    if Config.DEMO_MODE:
        return list(Config.TEMPLATES.values())
    hdrs = _headers()
    if not hdrs:
        return []
    resp = requests.get(
        f"{DS_API}/templates",
        headers=hdrs,
        params={"count": 50, "order_by": "name"},
        timeout=15
    )
    if resp.status_code != 200:
        return []
    raw = resp.json().get("envelopeTemplates", [])
    enriched = []
    tmpl_lookup = {v["id"]: v for v in Config.TEMPLATES.values()}
    for t in raw:
        meta = tmpl_lookup.get(t.get("templateId"), {})
        enriched.append({**t, **meta})
    return enriched


def send_template_to_recipient(template_id, role_name, signer_name, signer_email):
    hdrs = _headers()
    if not hdrs:
        return None, "Not authenticated"

    body = {
        "templateId": template_id,
        "templateRoles": [{
            "email": signer_email,
            "name": signer_name,
            "roleName": role_name,
        }],
        "status": "sent",
    }
    resp = requests.post(f"{DS_API}/envelopes", headers=hdrs, json=body, timeout=15)
    if resp.status_code not in (200, 201):
        return None, resp.text
    return resp.json(), None


# ─── Navigator / Agreement Manager ────────────────────────────────────────────

def get_agreements(limit=20):
    if Config.DEMO_MODE:
        return _demo_agreements(), False
    hdrs = _headers()
    if not hdrs:
        return [], False
    resp = requests.get(
        f"{Config.DS_BASE_URI}/api/navigator/v1/accounts/{Config.DS_ACCOUNT_ID}/agreements",
        headers=hdrs,
        params={"limit": limit},
        timeout=15
    )
    if resp.status_code == 403:
        return _demo_agreements(), True
    if resp.status_code != 200:
        return [], False
    return resp.json().get("data", []), False


# ─── Maestro Workflows ────────────────────────────────────────────────────────

def get_workflows():
    if Config.DEMO_MODE:
        return _demo_workflows(), False
    hdrs = _headers()
    if not hdrs:
        return [], False
    resp = requests.get(
        f"{Config.DS_BASE_URI}/api/maestro/v1/accounts/{Config.DS_ACCOUNT_ID}/workflows",
        headers=hdrs,
        timeout=15
    )
    if resp.status_code == 403:
        return _demo_workflows(), True
    if resp.status_code != 200:
        return [], False
    return resp.json().get("value", []), False


# ─── Reports / Analytics ──────────────────────────────────────────────────────

def get_envelope_stats():
    envelopes = get_envelopes(from_date="2025-01-01", count=100)
    if not envelopes:
        return _demo_stats()

    stats = {
        "completed": 0, "sent": 0, "declined": 0,
        "voided": 0, "created": 0, "total": len(envelopes),
    }
    monthly = {}
    for e in envelopes:
        s = e.get("status", "created")
        if s in stats:
            stats[s] += 1
        # monthly breakdown
        date_str = e.get("statusChangedDateTime", e.get("createdDateTime", ""))
        if date_str:
            try:
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                key = dt.strftime("%b %Y")
                monthly.setdefault(key, {"completed": 0, "sent": 0, "other": 0})
                if s == "completed":
                    monthly[key]["completed"] += 1
                elif s == "sent":
                    monthly[key]["sent"] += 1
                else:
                    monthly[key]["other"] += 1
            except Exception:
                pass

    stats["monthly"] = monthly
    stats["completion_rate"] = round(
        stats["completed"] / stats["total"] * 100 if stats["total"] else 0, 1
    )
    return stats


# ─── Demo / Mock Data ─────────────────────────────────────────────────────────

def _demo_envelopes():
    return [
        {"envelopeId": "demo-001", "subject": "NDA - TechVendor Solutions", "status": "completed",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-01T10:00:00Z",
         "statusChangedDateTime": "2026-06-01T11:30:00Z", "recipientsCount": "1"},
        {"envelopeId": "demo-002", "subject": "MSA - Clearfield IT Services", "status": "sent",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-05T14:00:00Z",
         "statusChangedDateTime": "2026-06-05T14:00:00Z", "recipientsCount": "2"},
        {"envelopeId": "demo-003", "subject": "Offer Letter - Jane Martinez", "status": "completed",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-08T09:00:00Z",
         "statusChangedDateTime": "2026-06-09T08:45:00Z", "recipientsCount": "1"},
        {"envelopeId": "demo-004", "subject": "Contract Request - Cloud Infrastructure RFP", "status": "declined",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-10T13:00:00Z",
         "statusChangedDateTime": "2026-06-11T09:00:00Z", "recipientsCount": "1"},
        {"envelopeId": "demo-005", "subject": "NDA - DataBridge Analytics", "status": "completed",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-12T11:00:00Z",
         "statusChangedDateTime": "2026-06-12T15:00:00Z", "recipientsCount": "1"},
        {"envelopeId": "demo-006", "subject": "MSA - Nexgen Consulting Group", "status": "sent",
         "senderName": "Corey Washington", "createdDateTime": "2026-06-15T10:00:00Z",
         "statusChangedDateTime": "2026-06-15T10:00:00Z", "recipientsCount": "3"},
    ]


def _demo_agreements():
    return [
        {"id": "agr-001", "type": "MSA", "title": "Clearfield IT Services — MSA 2026",
         "status": "COMPLETE", "parties": [{"name_in_agreement": "State of Demo"}],
         "provisions": {"effective_date": "2026-01-01", "expiration_date": "2027-01-01",
                        "renewal_type": "AUTO_RENEW", "total_value": 250000}},
        {"id": "agr-002", "type": "NDA", "title": "TechVendor Solutions — NDA",
         "status": "COMPLETE", "parties": [{"name_in_agreement": "TechVendor Solutions"}],
         "provisions": {"effective_date": "2026-03-15", "expiration_date": "2028-03-15",
                        "renewal_type": "NONE", "total_value": 0}},
        {"id": "agr-003", "type": "SOW", "title": "DataBridge Analytics — SOW Q2",
         "status": "COMPLETE", "parties": [{"name_in_agreement": "DataBridge Analytics"}],
         "provisions": {"effective_date": "2026-04-01", "expiration_date": "2026-09-30",
                        "renewal_type": "NONE", "total_value": 87500}},
        {"id": "agr-004", "type": "GRANT", "title": "Rural Broadband Grant Agreement",
         "status": "COMPLETE", "parties": [{"name_in_agreement": "County of Ridgecrest"}],
         "provisions": {"effective_date": "2026-05-01", "expiration_date": "2028-05-01",
                        "renewal_type": "NONE", "total_value": 1200000}},
        {"id": "agr-005", "type": "MOU", "title": "Dept. of Transportation — Data Sharing MOU",
         "status": "PENDING", "parties": [{"name_in_agreement": "Dept. of Transportation"}],
         "provisions": {"effective_date": None, "expiration_date": None,
                        "renewal_type": "NONE", "total_value": 0}},
    ]


def _demo_workflows():
    return [
        {"id": "wf-001", "name": "Vendor NDA → Contract Intake → Legal Review",
         "status": "active", "triggerType": "API",
         "description": "End-to-end onboarding workflow: NDA signing, contract request intake, legal review routing, and final execution.",
         "steps": 4, "instances": 12},
        {"id": "wf-002", "name": "New Hire Onboarding — Full Packet",
         "status": "active", "triggerType": "API",
         "description": "Automated HR onboarding: offer letter, benefits enrollment, IT access request, and acknowledgment forms.",
         "steps": 5, "instances": 8},
        {"id": "wf-003", "name": "Grant Agreement — Multi-Agency Approval",
         "status": "active", "triggerType": "API",
         "description": "Routes grant agreements through program officer, finance, and executive approval before recipient signing.",
         "steps": 6, "instances": 3},
        {"id": "wf-004", "name": "IT Vendor MSA — Procurement Cycle",
         "status": "paused", "triggerType": "API",
         "description": "Procurement workflow for IT vendor MSAs over $50K: legal, procurement officer, and CIO sign-off chain.",
         "steps": 4, "instances": 0},
    ]


def _demo_stats():
    return {
        "completed": 42, "sent": 7, "declined": 3, "voided": 2, "created": 1,
        "total": 55, "completion_rate": 76.4,
        "monthly": {
            "Jan 2026": {"completed": 8, "sent": 1, "other": 1},
            "Feb 2026": {"completed": 7, "sent": 2, "other": 0},
            "Mar 2026": {"completed": 9, "sent": 1, "other": 1},
            "Apr 2026": {"completed": 6, "sent": 2, "other": 1},
            "May 2026": {"completed": 7, "sent": 0, "other": 0},
            "Jun 2026": {"completed": 5, "sent": 1, "other": 0},
        }
    }
