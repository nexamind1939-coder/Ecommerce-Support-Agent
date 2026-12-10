
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="Ecommerce Support Agent",
    page_icon="🛍️",
    layout="centered"
)

st.title("🛍️ Ecommerce Support Agent")
st.caption("AI-powered customer support assistant")

# Check backend
try:
    response = requests.get(f"{API_URL}/health", timeout=5)
    backend_online = response.status_code == 200
except requests.RequestException:
    backend_online = False

if backend_online:
    st.success("Backend connected")
else:
    st.error("Backend is offline. Start FastAPI first.")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_message = st.chat_input("How can I help you today?")

if user_message:
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        if not backend_online:
            reply = "Backend is offline. Please start FastAPI."
            st.error(reply)
        else:
            try:
                result = requests.post(
                    f"{API_URL}/chat",
                    json={"message": user_message},
                    timeout=60
                )

                result.raise_for_status()
                data = result.json()

                reply = data["reply"]
                route = data["route"]

                st.markdown(reply)
                st.caption(f"Agent route: {route}")

            except requests.RequestException as error:
                reply = f"API error: {error}"
                st.error(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
