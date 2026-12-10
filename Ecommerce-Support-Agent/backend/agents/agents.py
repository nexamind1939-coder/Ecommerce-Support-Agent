
"""
NexaShop Ecommerce Support Agent
Managing Agent + Order Agent + Support Agent

LLM providers:
- DeepSeek
- Google Gemini
- OpenAI

Agents:
- ORDER_CART
- ORDER_QUERY
- SUPPORT_FAQ
- ESCALATE
"""

import csv
import os
import re
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    print(
        "python-dotenv is not installed. "
        "Environment variables must be set manually."
    )


# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR.parent / "data"
KNOWLEDGE_BASE_DIR = BASE_DIR.parent / "knowledge_base"

CART_CSV = DATA_DIR / "cart.csv"
ORDERS_XLSX = DATA_DIR / "orders.xlsx"

FAQ_MD = KNOWLEDGE_BASE_DIR / "faq.md"
FAQ_PDF = KNOWLEDGE_BASE_DIR / "faq.pdf"


# --------------------------------------------------
# ROUTES AND MODEL CONFIGURATION
# --------------------------------------------------

ROUTES = (
    "ORDER_CART",
    "ORDER_QUERY",
    "SUPPORT_FAQ",
    "ESCALATE"
)

ACTIVE_LLM = os.getenv(
    "ACTIVE_LLM",
    "deepseek"
).strip().lower()

DEEPSEEK_MODEL = os.getenv(
    "DEEPSEEK_MODEL",
    "deepseek-flash"
)

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


# --------------------------------------------------
# LLM HELPER - DEEPSEEK / GEMINI / OPENAI
# --------------------------------------------------

def _chat(system, user):
    """
    Sends a prompt to the selected LLM provider.

    Supported providers:
    - deepseek
    - gemini
    - openai

    Configure ACTIVE_LLM in the .env file.
    """

    provider = os.getenv(
        "ACTIVE_LLM",
        "deepseek"
    ).strip().lower()

    # ----------------------------------------------
    # DEEPSEEK CONFIGURATION
    # ----------------------------------------------

    if provider == "deepseek":

        api_key = os.getenv(
            "DEEPSEEK_API_KEY"
        )

        model = os.getenv(
            "DEEPSEEK_MODEL",
            "deepseek-flash"
        )

        base_url = os.getenv(
            "DEEPSEEK_BASE_URL",
            "https://api.deepseek.com"
        )

    # ----------------------------------------------
    # GEMINI CONFIGURATION
    # ----------------------------------------------

    elif provider == "gemini":

        api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        base_url = os.getenv(
            "GEMINI_BASE_URL",
            "https://generativelanguage.googleapis.com/v1beta/openai/"
        )

    # ----------------------------------------------
    # OPENAI CONFIGURATION
    # ----------------------------------------------

    elif provider == "openai":

        api_key = os.getenv(
            "OPENAI_API_KEY"
        )

        model = os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini"
        )

        base_url = os.getenv(
            "OPENAI_BASE_URL"
        ) or None

    else:

        print(
            "Unsupported LLM provider:",
            provider
        )

        return None

    # ----------------------------------------------
    # API KEY VALIDATION
    # ----------------------------------------------

    if not api_key:

        print(
            f"{provider.upper()} API key is missing in .env"
        )

        return None

    # ----------------------------------------------
    # API REQUEST
    # ----------------------------------------------

    try:

        from openai import OpenAI

        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=60.0
        )

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": system
                },
                {
                    "role": "user",
                    "content": user
                }
            ],
            temperature=0.2
        )

        result = response.choices[0].message.content

        return (
            result.strip()
            if result
            else None
        )

    except Exception as error:

        print(
            f"{provider.upper()} LLM error:",
            error
        )

        return None


# --------------------------------------------------
# MANAGING AGENT - CLASSIFICATION
# --------------------------------------------------

CLASSIFY_SYSTEM = """
You are an ecommerce customer support router.

Classify the customer message into exactly ONE label:

ORDER_CART:
Customer wants to add products to their shopping cart.

ORDER_QUERY:
Customer asks about an existing order, order status,
delivery, tracking, or an order ID.

SUPPORT_FAQ:
Customer asks general store questions, return policies,
refunds, shipping policies, payment methods, or product FAQs.

ESCALATE:
Customer requests a human support agent or expresses
serious dissatisfaction, anger, or a complaint.

Return ONLY one label:
ORDER_CART, ORDER_QUERY, SUPPORT_FAQ, or ESCALATE.
"""


def _classify_fallback(message):

    m = message.lower()

    # Human support and complaints
    if re.search(
        r"\b(human|agent|unacceptable|complaint|"
        r"useless|angry|furious|manager|"
        r"speak to someone|real person)\b",
        m
    ):
        return "ESCALATE"

    # Shopping cart
    if re.search(
        r"\b(add|cart|buy|purchase)\b",
        m
    ):
        return "ORDER_CART"

    # Existing order lookup
    if re.search(
        r"\b(order|ord\s*-?\d+|track|tracking|"
        r"status|package|parcel|delivery status)\b|where('s| is)",
        m
    ):
        return "ORDER_QUERY"

    return "SUPPORT_FAQ"


def classify(message):

    output = _chat(
        CLASSIFY_SYSTEM,
        message
    )

    if output:

        label = (
            output.strip()
            .upper()
            .split()[0]
            .strip(".,:")
        )

        if label in ROUTES:
            return label

    return _classify_fallback(message)


# --------------------------------------------------
# ORDER AGENT - CART MANAGEMENT
# --------------------------------------------------

def cart_add(message):

    items_text = _chat(
        """
        You are a shopping cart extraction assistant.

        Extract the products and quantities from the customer's
        message.

        Return one item per line in this format:
        quantity x product name

        Do not add explanations.
        """,
        message
    )

    lines = []

    if items_text:

        lines = [
            line.strip("- *").strip()
            for line in items_text.splitlines()
            if line.strip()
        ]

    if not lines:

        cleaned = re.sub(
            r"(?i)\b(please\s+)?(add|put)\b|"
            r"\bto (my|the) cart\b",
            "",
            message
        ).strip(" .,")

        lines = [
            cleaned or message.strip()
        ]

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    new_file = not CART_CSV.exists()

    with CART_CSV.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if new_file:

            writer.writerow([
                "item",
                "added_from_message"
            ])

        for item in lines:

            writer.writerow([
                item,
                message
            ])

    return (
        "Added to your cart:\n"
        + "\n".join(
            f"- {item}" for item in lines
        )
    )


# --------------------------------------------------
# ORDER AGENT - ORDER LOOKUP
# --------------------------------------------------

def normalize_order_id(value):

    return re.sub(
        r"[\s-]",
        "",
        str(value)
    ).upper()


def order_query(message):

    if not ORDERS_XLSX.exists():

        return (
            "Order database missing. "
            "Please check backend/data/orders.xlsx."
        )

    try:

        df = pd.read_excel(ORDERS_XLSX)

        required_columns = {
            "order_id",
            "email",
            "item",
            "status",
            "expected_delivery"
        }

        missing = required_columns - set(df.columns)

        if missing:

            return (
                "Order database is missing columns: "
                + ", ".join(sorted(missing))
            )

        df["normalized_order_id"] = (
            df["order_id"].apply(normalize_order_id)
        )

        df["normalized_email"] = (
            df["email"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        ids = [
            normalize_order_id(i)
            for i in re.findall(
                r"ord\s*-?\s*\d+",
                message,
                flags=re.IGNORECASE
            )
        ]

        emails = [
            e.lower()
            for e in re.findall(
                r"[\w.\-+]+@[\w\-]+\.[\w.\-]+",
                message
            )
        ]

        hits = df.iloc[0:0]

        if ids:

            hits = df[
                df["normalized_order_id"].isin(ids)
            ]

        if hits.empty and emails:

            hits = df[
                df["normalized_email"].isin(emails)
            ]

        if hits.empty:

            return (
                "Order not found. "
                "Please provide your order ID or email."
            )

        results = []

        for row in hits.itertuples():

            results.append(
                f"- {row.order_id}: {row.item} - "
                f"{row.status}, expected "
                f"{row.expected_delivery}"
            )

        return (
            "Here is your order information:\n"
            + "\n".join(results)
        )

    except Exception as error:

        print(
            "Order lookup error:",
            error
        )

        return (
            "Unable to access the order database. "
            "Please try again."
        )


# --------------------------------------------------
# SUPPORT AGENT - READ FAQ DOCUMENT
# --------------------------------------------------

def _faq_sections():

    content = ""

    # Try Markdown FAQ first
    if FAQ_MD.exists():

        try:

            content = FAQ_MD.read_text(
                encoding="utf-8"
            )

        except Exception as error:

            print(
                "FAQ Markdown error:",
                error
            )

    # If Markdown is empty, read PDF
    if not content.strip() and FAQ_PDF.exists():

        try:

            from pypdf import PdfReader

            reader = PdfReader(
                str(FAQ_PDF)
            )

            content = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        except Exception as error:

            print(
                "FAQ PDF error:",
                error
            )

            return []

    if not content.strip():
        return []

    # Split Markdown headings and numbered PDF headings
    sections = re.split(
        r"(?m)(?=^\s*(?:#{1,3}\s+|\d{1,2}\.\s+))",
        content
    )

    sections = [
        section.strip()
        for section in sections
        if section.strip()
    ]

    return sections


# --------------------------------------------------
# SUPPORT AGENT - FAQ ANSWER
# --------------------------------------------------

def faq_answer(message):

    sections = _faq_sections()

    if not sections:

        return (
            "Sorry, I couldn't find any FAQ information. "
            "Please check backend/knowledge_base/faq.pdf."
        )

    stop_words = {
        "what", "is", "the", "a", "an", "are",
        "your", "my", "do", "you", "i", "how",
        "can", "please", "for", "to", "of", "in",
        "on", "and", "does", "with", "me", "we",
        "when", "where", "which", "would", "could",
        "should", "tell", "about"
    }

    def tokens(text):

        return set(
            re.findall(
                r"[a-z]+",
                text.lower()
            )
        )

    words = tokens(message) - stop_words

    def score(section):

        heading, _, body = section.partition("\n")

        return (
            2 * len(words & tokens(heading))
            + len(words & tokens(body))
        )

    best_section = max(
        sections,
        key=score
    )

    if score(best_section) == 0:

        return (
            "I couldn't find a relevant answer in "
            "the FAQ document. Would you like human support?"
        )

    system_prompt = """
    You are a professional ecommerce customer support assistant.

    Answer the customer's question using ONLY the FAQ
    information provided.

    Rules:
    1. Do not invent policies or information.
    2. Do not use outside knowledge.
    3. If the FAQ does not contain the answer, say so.
    4. Keep the answer concise and friendly.
    5. Answer only the question asked.
    6. Do not reproduce the entire FAQ section unless necessary.
    """

    user_prompt = f"""
    FAQ INFORMATION:

    {best_section}

    CUSTOMER QUESTION:

    {message}

    Give a direct answer in 2-4 sentences.
    """

    answer = _chat(
        system_prompt,
        user_prompt
    )

    if answer:
        return answer

    # Fallback if the selected LLM is not configured
    # or the API request fails
    return best_section


# --------------------------------------------------
# SUPPORT AGENT - GMAIL ESCALATION
# --------------------------------------------------



def escalate(message):

    """Send customer issues to human support through Gmail API."""

    from backend.tools.gmail_tools import send_gmail_escalation

    return send_gmail_escalation(
        message=message,
        subject="NexaShop | Customer Support Escalation"
    )


# --------------------------------------------------
# MAIN AGENT ROUTER
# --------------------------------------------------

def handle_message(message):

    if not message or not message.strip():

        return (
            "Please enter a message.",
            "INVALID"
        )

    route = classify(message)

    if route == "ORDER_CART":

        reply = cart_add(message)

    elif route == "ORDER_QUERY":

        reply = order_query(message)

    elif route == "ESCALATE":

        reply = escalate(message)

    else:

        reply = faq_answer(message)

    return reply, route
