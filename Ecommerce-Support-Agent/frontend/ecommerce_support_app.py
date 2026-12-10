"""
Ecommerce Support Agent — polished Streamlit customer portal
Run from the project root:
    python -m streamlit run frontend/app.py
"""

import os
import requests
import streamlit as st

from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# FastAPI backend configuration
API_BASE = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8765"
).rstrip("/")

CHAT_URL = f"{API_BASE}/chat"
HEALTH_URL = f"{API_BASE}/health"

st.set_page_config(
    page_title="NexaShop | Customer Care",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual design ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --ink: #172033;
  --muted: #68758a;
  --line: #e7ebf2;
  --surface: #ffffff;
  --canvas: #f5f7fb;
  --brand: #5b5ce2;
  --brand-dark: #4142bd;
  --mint: #e9fbf4;
}
html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif;
}
.stApp {
  background:
    radial-gradient(circle at 88% 0%, rgba(91,92,226,.08), transparent 27rem),
    var(--canvas);
  color: var(--ink);
}
.block-container {
  max-width: 1240px;
  padding-top: 1.6rem;
  padding-bottom: 3rem;
}
h1, h2, h3 {
  font-family: 'Manrope', sans-serif !important;
  letter-spacing: -0.035em;
  color: var(--ink);
}
[data-testid="stSidebar"] {
  background: #11182b;
  border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] * { color: #eef2ff !important; }
[data-testid="stSidebar"] .stCaption { color: #aab4ca !important; }
.brand-mark {
  display:flex; align-items:center; gap:11px; margin: .4rem 0 2rem;
}
.brand-icon {
  width:42px; height:42px; border-radius:14px;
  display:flex; align-items:center; justify-content:center;
  background:linear-gradient(135deg,#7778ff,#4c4dd0);
  font-size:21px; box-shadow:0 8px 22px rgba(91,92,226,.35);
}
.brand-name {font:800 17px Manrope,sans-serif; color:#fff;}
.brand-sub {font-size:11px; color:#aab4ca; margin-top:2px;}
.side-label {
  color:#8491aa; text-transform:uppercase; letter-spacing:.13em;
  font-size:10px; font-weight:700; margin:1.4rem 0 .65rem;
}
.side-card {
  border:1px solid rgba(255,255,255,.12); border-radius:14px;
  padding:13px; background:rgba(255,255,255,.045); margin:10px 0;
}
.hero {
  background:linear-gradient(115deg,#20294a 0%,#343b83 58%,#5b5ce2 100%);
  border-radius:24px; padding:30px 32px; color:white;
  box-shadow:0 16px 40px rgba(39,48,110,.16);
  position:relative; overflow:hidden; margin-bottom:22px;
}
.hero:after {
  content:""; position:absolute; width:260px; height:260px; border-radius:50%;
  border:1px solid rgba(255,255,255,.14); right:-60px; top:-115px;
  box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025);
}
.hero-kicker {
  color:#c8ccff; font-size:11px; font-weight:700;
  letter-spacing:.16em; text-transform:uppercase;
}
.hero-title {
  font:800 clamp(25px,3vw,36px) Manrope,sans-serif;
  line-height:1.15; color:white; margin:10px 0 9px;
}
.hero-copy {color:#e1e5ff; font-size:14px; max-width:610px; line-height:1.65;}
.hero-pill {
  display:inline-block; border:1px solid rgba(255,255,255,.25);
  background:rgba(255,255,255,.1); border-radius:99px;
  padding:7px 11px; font-size:11px; color:white; margin-top:17px;
}
.metric {
  background:white; border:1px solid var(--line); border-radius:17px;
  padding:16px 18px; min-height:90px; box-shadow:0 4px 15px rgba(24,39,75,.035);
}
.metric-label {font-size:11px; color:var(--muted); font-weight:600;}
.metric-value {font:800 20px Manrope,sans-serif; color:var(--ink); margin-top:5px;}
.section-head {font:800 17px Manrope,sans-serif; margin:20px 0 10px; color:var(--ink);}
.info-card {
  background:white; border:1px solid var(--line); border-radius:16px;
  padding:16px; height:100%; box-shadow:0 4px 15px rgba(24,39,75,.025);
}
.info-icon {
  width:36px;height:36px;border-radius:11px;background:#f0f0ff;
  display:flex;align-items:center;justify-content:center;font-size:17px;
  margin-bottom:10px;
}
.info-title {font:700 13px Manrope,sans-serif;color:var(--ink);margin-bottom:5px;}
.info-copy {font-size:12px;color:var(--muted);line-height:1.55;}
div[data-testid="stChatMessage"] {
  background:white; border:1px solid var(--line);
  border-radius:16px; padding:12px 15px; margin-bottom:10px;
  box-shadow:0 3px 12px rgba(24,39,75,.025);
}
div[data-testid="stChatInput"] {
  border-radius:18px;
}
.stButton > button {
  border-radius:11px; border:1px solid var(--line);
  font-weight:600; min-height:39px;
}
.stButton > button[kind="primary"] {
  background:var(--brand); border-color:var(--brand);
}
.route-chip {
  display:inline-block; padding:5px 9px; border-radius:99px;
  background:#eeefff; color:#4546b9; font-size:10px;
  font-weight:700; letter-spacing:.04em;
}
.footer {
  border-top:1px solid var(--line); margin-top:28px; padding-top:15px;
  color:#8a94a6; font-size:11px; text-align:center;
}
[data-testid="stStatusWidget"] {visibility:hidden;height:0;}
</style>
""", unsafe_allow_html=True)

# ---------- Helpers ----------
def check_api():
    try:
        response = requests.get(HEALTH_URL, timeout=3)
        response.raise_for_status()
        return True
    except requests.RequestException:
        return False

def ask_agent(message: str):
    response = requests.post(
        CHAT_URL,
        json={"message": message},
        timeout=300,
    )
    response.raise_for_status()
    data = response.json()
    return data.get("reply", "I couldn't generate a response."), data.get("route", "UNKNOWN")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_route" not in st.session_state:
    st.session_state.last_route = "—"
if "request_count" not in st.session_state:
    st.session_state.request_count = 0

api_online = check_api()

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("""
    <div class="brand-mark">
      <div class="brand-icon">✦</div>
      <div>
        <div class="brand-name">NexaShop Care</div>
        <div class="brand-sub">Intelligent customer experience</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="side-label">Workspace</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="side-card"><b>💬 Customer assistant</b><br>'
        '<span style="font-size:11px;color:#aab4ca">Chat with our support team</span></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="side-label">System status</div>', unsafe_allow_html=True)
    if api_online:
        st.success("API connected", icon="🟢")
    else:
        st.error("API offline — start FastAPI", icon="🔴")
    st.caption(f"Backend: {API_BASE}")

    st.markdown('<div class="side-label">Quick actions</div>', unsafe_allow_html=True)
    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_route = "—"
        st.rerun()

    st.markdown('<div class="side-label">How it works</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="side-card">
      <div style="font-size:12px;line-height:1.8;color:#d8def0">
      <b>01</b> Managing Agent routes your request<br>
      <b>02</b> Order Agent checks cart and orders<br>
      <b>03</b> Support Agent searches store FAQs<br>
      <b>04</b> Gmail escalation can reach a human
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("Please don't share passwords, CVVs or one-time passwords.")

# ---------- Main hero ----------
st.markdown("""
<div class="hero">
  <div class="hero-kicker">NEXASHOP · CUSTOMER CARE</div>
  <div class="hero-title">A better way to get<br>the help you need.</div>
  <div class="hero-copy">
    Track an order, manage your cart, understand store policies,
    or ask our support assistant. Your request is routed to the
    right specialist automatically.
  </div>
  <div class="hero-pill">✦ AI-assisted support · Human escalation available</div>
</div>
""", unsafe_allow_html=True)

# ---------- Metrics ----------
m1, m2, m3 = st.columns(3)
with m1:
    st.markdown(
        f'<div class="metric"><div class="metric-label">CONVERSATION MESSAGES</div>'
        f'<div class="metric-value">{len(st.session_state.messages)}</div></div>',
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        f'<div class="metric"><div class="metric-label">REQUESTS THIS SESSION</div>'
        f'<div class="metric-value">{st.session_state.request_count}</div></div>',
        unsafe_allow_html=True,
    )
with m3:
    st.markdown(
        f'<div class="metric"><div class="metric-label">LAST ROUTE</div>'
        f'<div class="metric-value" style="font-size:14px;margin-top:10px">{st.session_state.last_route}</div></div>',
        unsafe_allow_html=True,
    )

# ---------- Support categories ----------
st.markdown('<div class="section-head">What can we help you with?</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, "📦", "Track an order", "Check shipment and delivery status.", "Where is my order ORD-1001?"),
    (c2, "🛒", "Shopping cart", "Add products to your cart.", "Add 2 wireless headphones to my cart"),
    (c3, "↩️", "Returns & refunds", "Understand returns and refund policies.", "What is your return policy?"),
    (c4, "🙋", "Human support", "Request help from a support specialist.", "I want to speak to a human agent"),
]
for col, icon, title, copy, prompt in cards:
    with col:
        st.markdown(
            f'<div class="info-card"><div class="info-icon">{icon}</div>'
            f'<div class="info-title">{title}</div><div class="info-copy">{copy}</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Ask about this", key=f"quick_{title}", use_container_width=True):
            st.session_state.pending_prompt = prompt

st.markdown('<div class="section-head">Your support conversation</div>', unsafe_allow_html=True)
st.caption("Ask in your own words. The assistant will select the appropriate support agent.")

# Render chat history
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("route"):
            st.markdown(
                f'<span class="route-chip">{item["route"]}</span>',
                unsafe_allow_html=True,
            )

# Handle quick prompt or typed chat
pending = st.session_state.pop("pending_prompt", None)
typed = st.chat_input("Example: Where is my order ORD-1001?")
user_message = pending or typed

if user_message:
    st.session_state.messages.append({
        "role": "user",
        "content": user_message,
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        if not api_online:
            reply = "The support service is currently offline. Please start the FastAPI backend and try again."
            route = "API_OFFLINE"
            st.error(reply)
        else:
            with st.spinner("Finding the right support specialist..."):
                try:
                    reply, route = ask_agent(user_message)
                    st.markdown(reply)
                    st.markdown(
                        f'<span class="route-chip">{route}</span>',
                        unsafe_allow_html=True,
                    )
                    st.session_state.request_count += 1
                    st.session_state.last_route = route
                except requests.RequestException as error:
                    reply = "I couldn't connect to the support service. Please try again."
                    route = "CONNECTION_ERROR"
                    st.error(reply)
                    st.caption(str(error))

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "route": route,
    })
    st.rerun()

st.markdown(
    '<div class="footer">NexaShop Care · Secure support experience · '
    'AI responses are based on your configured store FAQ and order records.</div>',
    unsafe_allow_html=True,
)
