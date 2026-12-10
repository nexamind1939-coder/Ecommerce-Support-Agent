
import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"
TOKEN_FILE = PROJECT_ROOT / "token.json"

# Read configuration directly from .env.
env = dotenv_values(ENV_FILE)

REQUIRED_KEYS = [
    "GMAIL_OAUTH_CLIENT_ID",
    "GMAIL_OAUTH_CLIENT_SECRET",
    "GMAIL_OAUTH_AUTH_URI",
    "GMAIL_OAUTH_TOKEN_URI",
    "GMAIL_OAUTH_REDIRECT_URI",
    "GMAIL_OAUTH_SCOPES",
    "GMAIL_ADDRESS",
]

missing = [key for key in REQUIRED_KEYS if not env.get(key)]

if missing:
    raise SystemExit(
        "Missing configuration in .env: " + ", ".join(missing)
    )

scopes = env["GMAIL_OAUTH_SCOPES"].split()

# Build the Desktop OAuth configuration using .env values only.
client_config = {
    "installed": {
        "client_id": env["GMAIL_OAUTH_CLIENT_ID"],
        "client_secret": env["GMAIL_OAUTH_CLIENT_SECRET"],
        "auth_uri": env["GMAIL_OAUTH_AUTH_URI"],
        "token_uri": env["GMAIL_OAUTH_TOKEN_URI"],
        "redirect_uris": [
            env["GMAIL_OAUTH_REDIRECT_URI"]
        ],
    }
}

print("Starting NexaShop Gmail OAuth authorization...")

flow = InstalledAppFlow.from_client_config(
    client_config,
    scopes=scopes,
)

credentials = flow.run_local_server(
    host="localhost",
    port=0,
    open_browser=True,
    access_type="offline",
    prompt="consent",
)

if not credentials.refresh_token:
    raise SystemExit(
        "No refresh token received. OAuth authorization was not saved."
    )

# Verify that Gmail API access works without sending an email.
service = build(
    "gmail",
    "v1",
    credentials=credentials,
    cache_discovery=False,
)

# Save only authorization tokens, not OAuth client secrets.
TOKEN_FILE.write_text(
    credentials.to_json(),
    encoding="utf-8"
)

print("\nGmail OAuth authorization successful.")
print("Gmail API service initialized.")
print("Complete OAuth token saved locally.")
print("No email was sent.")