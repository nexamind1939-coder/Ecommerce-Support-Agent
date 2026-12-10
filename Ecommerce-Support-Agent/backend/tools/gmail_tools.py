
import os
import base64
from pathlib import Path
from urllib.parse import urlparse
from email.message import EmailMessage

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

CLIENT_ID = os.getenv("GMAIL_OAUTH_CLIENT_ID", "").strip()
CLIENT_SECRET = os.getenv("GMAIL_OAUTH_CLIENT_SECRET", "").strip()
AUTH_URI = os.getenv("GMAIL_OAUTH_AUTH_URI", "").strip()
TOKEN_URI = os.getenv("GMAIL_OAUTH_TOKEN_URI", "").strip()
REDIRECT_URI = os.getenv(
    "GMAIL_OAUTH_REDIRECT_URI", "http://localhost"
).strip()

SCOPES = os.getenv(
    "GMAIL_OAUTH_SCOPES",
    "https://www.googleapis.com/auth/gmail.send"
).split()

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "").strip()
ESCALATION_TO = os.getenv("ESCALATION_TO", "").strip()

TOKEN_FILE = PROJECT_ROOT / os.getenv(
    "GMAIL_OAUTH_TOKEN_FILE", "token.json"
)


# --------------------------------------------------
# CONFIGURATION VALIDATION
# --------------------------------------------------

def validate_gmail_config():

    required = {
        "GMAIL_OAUTH_CLIENT_ID": CLIENT_ID,
        "GMAIL_OAUTH_CLIENT_SECRET": CLIENT_SECRET,
        "GMAIL_OAUTH_AUTH_URI": AUTH_URI,
        "GMAIL_OAUTH_TOKEN_URI": TOKEN_URI,
        "GMAIL_OAUTH_SCOPES": SCOPES,
        "GMAIL_ADDRESS": GMAIL_ADDRESS,
        "ESCALATION_TO": ESCALATION_TO,
    }

    missing = [
        key for key, value in required.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Missing Gmail settings in .env: "
            + ", ".join(missing)
        )

    if "https://www.googleapis.com/auth/gmail.send" not in SCOPES:
        raise RuntimeError(
            "GMAIL_OAUTH_SCOPES must include gmail.send."
        )


# --------------------------------------------------
# GMAIL API AUTHENTICATION
# --------------------------------------------------

def get_gmail_service():

    validate_gmail_config()

    credentials = None

    # Reuse existing OAuth token
    if TOKEN_FILE.exists():

        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    # Refresh expired credentials
    if credentials and credentials.expired and credentials.refresh_token:

        try:
            credentials.refresh(Request())

        except RefreshError:
            credentials = None

    # Start browser authorization if needed
    if not credentials or not credentials.valid:

        parsed_uri = urlparse(REDIRECT_URI)

        if parsed_uri.scheme != "http" or parsed_uri.hostname not in (
            "localhost", "127.0.0.1"
        ):
            raise RuntimeError(
                "GMAIL_OAUTH_REDIRECT_URI must use localhost "
                "for the Desktop OAuth flow."
            )

        client_config = {
            "installed": {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "auth_uri": AUTH_URI,
                "token_uri": TOKEN_URI,
                "redirect_uris": [REDIRECT_URI],
            }
        }

        flow = InstalledAppFlow.from_client_config(
            client_config,
            SCOPES
        )

        credentials = flow.run_local_server(
            host=parsed_uri.hostname,
            port=0,
            open_browser=True,
            access_type="offline",
            prompt="consent"
        )

    # Save or refresh local OAuth token
    TOKEN_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    TOKEN_FILE.write_text(
        credentials.to_json(),
        encoding="utf-8"
    )

    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


# --------------------------------------------------
# SEND GMAIL ESCALATION
# --------------------------------------------------

def send_gmail_escalation(
    message: str,
    subject: str = "NexaShop Customer Support Escalation"
) -> str:

    try:

        if not message or not message.strip():
            return "ESCALATION_FAILED: Customer issue is empty."

        service = get_gmail_service()

        email = EmailMessage()

        email["To"] = ESCALATION_TO
        email["From"] = GMAIL_ADDRESS
        email["Subject"] = subject

        email.set_content(
            "NEXASHOP CUSTOMER SUPPORT ESCALATION\n\n"
            "Customer issue:\n\n"
            + message
            + "\n\nPlease review this case and contact the customer."
        )

        encoded_message = base64.urlsafe_b64encode(
            email.as_bytes()
        ).decode("utf-8")

        result = (
            service.users()
            .messages()
            .send(
                userId="me",
                body={"raw": encoded_message}
            )
            .execute()
        )

        return (
            "ESCALATION_SUCCESS: Email sent successfully. "
            f"Message ID: {result.get('id', 'Unavailable')}"
        )

    except Exception as error:

        return (
            "ESCALATION_FAILED: "
            + type(error).__name__
            + ": "
            + str(error)
        )
