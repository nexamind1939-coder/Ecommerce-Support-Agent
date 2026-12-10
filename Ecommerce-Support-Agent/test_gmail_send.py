
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent / ".env")

from backend.tools.gmail_tools import send_gmail_escalation

result = send_gmail_escalation(
    message=(
        "This is a test email from NexaShop Support Agent. "
        "Testing Gmail API OAuth integration. "
        "No customer escalation is being created."
    ),
    subject="NexaShop - Gmail API Test"
)

print("\nGMAIL TEST RESULT:")
print(result)
