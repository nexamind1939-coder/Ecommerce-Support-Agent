
import os
import smtplib
import ssl
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

gmail = os.getenv("GMAIL_ADDRESS", "").strip()
password = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")

if not gmail or not password:
    raise SystemExit("Gmail credentials are missing from .env")

stage = "Starting"

try:
    stage = "Connecting to Gmail"
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:

        stage = "EHLO"
        print("1. Connected:", smtp.ehlo()[0])

        stage = "STARTTLS"
        smtp.starttls(context=ssl.create_default_context())
        print("2. TLS connection established")

        stage = "EHLO after TLS"
        smtp.ehlo()
        print("3. EHLO successful")

        stage = "Gmail authentication"
        smtp.login(gmail, password)
        print("4. Gmail authentication successful")

    print("\nSUCCESS: SMTP connection and authentication work.")
    print("No email was sent.")

except Exception as error:
    print("\nSMTP TEST FAILED")
    print("Failure stage:", stage)
    print("Error type:", type(error).__name__)
    print("Error:", str(error))
