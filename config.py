import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    PORT = int(os.getenv("PORT", 5001))

    # DocuSign OAuth
    DS_INTEGRATION_KEY = os.getenv("DOCUSIGN_INTEGRATION_KEY", "")
    DS_CLIENT_SECRET   = os.getenv("DOCUSIGN_CLIENT_SECRET", "")
    DS_REDIRECT_URI    = os.getenv("DOCUSIGN_REDIRECT_URI", "http://localhost:5001/auth/callback")
    DS_AUTH_SERVER     = os.getenv("DOCUSIGN_AUTH_SERVER", "https://account.docusign.com")
    DS_SCOPES          = "signature extended"

    # DocuSign Account
    DS_ACCOUNT_ID  = os.getenv("DOCUSIGN_ACCOUNT_ID", "e6ecbed2-05d3-4aa4-8484-2dab16b9eb73")
    DS_BASE_URI    = os.getenv("DOCUSIGN_BASE_URI", "https://na3.docusign.net")

    DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

    # Known templates on the Fontara demo account
    TEMPLATES = {
        "nda": {
            "id": "62b02601-048a-420a-92fa-9401de7c56e8",
            "name": "Non-Disclosure Agreement",
            "description": "Standard NDA for state vendors, contractors, and partners requiring confidentiality.",
            "role": "Signer",
            "icon": "shield",
            "use_case": "Vendor Onboarding",
            "gov_scenario": "Required before sharing sensitive state data with IT vendors or consultants.",
        },
        "contract_request": {
            "id": "5c1f7f9c-0d45-4aa7-b04c-8f62cc3ed345",
            "name": "Contract Request Form",
            "description": "Formal contract intake form routed through departmental approval chain.",
            "role": "Signer",
            "icon": "file-plus",
            "use_case": "Procurement",
            "gov_scenario": "Initiates the procurement workflow for new state contracts over $25,000.",
        },
        "offer_letter": {
            "id": "9dc460be-d351-4939-9fc9-eb14932ed6fd",
            "name": "Employment Offer Letter",
            "description": "Formal offer letter for new state employees with benefits overview.",
            "role": "New Hire",
            "icon": "user-check",
            "use_case": "HR Onboarding",
            "gov_scenario": "Delivered digitally to new hires in state agencies; accepts e-signature for immediate onboarding.",
        },
        "hr_offer": {
            "id": "564e869e-1707-4bef-997c-989000e1e7d1",
            "name": "HR Offer Letter (DocGen)",
            "description": "Dynamic offer letter with personalized fields auto-populated via DocuSign Docgen.",
            "role": "Candidate",
            "icon": "briefcase",
            "use_case": "HR Onboarding",
            "gov_scenario": "Automated offer generation for high-volume hiring seasons in state agencies.",
        },
        "msa": {
            "id": "d5758ef3-fcaf-4028-a124-1a401db5c876",
            "name": "Master Service Agreement",
            "description": "Comprehensive MSA governing ongoing vendor relationships for state IT contracts.",
            "role": "Signer",
            "icon": "file-text",
            "use_case": "IT Procurement",
            "gov_scenario": "Standard agreement template for state technology vendors and SaaS providers.",
        },
    }
