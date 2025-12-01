import streamlit as st
import requests
import time

# -------------------------------
# 🔧 CONFIG
# -------------------------------
st.set_page_config(page_title="Offline AI Chatbot", page_icon="🤖", layout="wide")

# -------------------------------
# 🎨 PAGE TITLE
# -------------------------------
st.markdown("""
<h1 style="text-align:center;">🤖 Offline AI Chatbot</h1>
<p style="text-align:center;">Powered by Local Model (LM Studio)</p>
<hr>
""", unsafe_allow_html=True)

# -------------------------------
# 🧠 SIDEBAR SETTINGS
# -------------------------------
st.sidebar.title("⚙️ Settings")
temperature = st.sidebar.slider("Creativity (temperature)", 0.0, 1.5, 0.7)
use_local = st.sidebar.checkbox("Use Local LM Studio Model", value=True)
lm_port = st.sidebar.text_input("LM Studio Port", value="1234")

# -------------------------------
# 💬 SESSION STATE FOR CHAT
# -------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    st.chat_message(msg["role"], avatar="🤖" if msg["role"]=="assistant" else "🙂").write(msg["content"])

# -------------------------------
# 📝 USER INPUT
# -------------------------------
user_input = st.chat_input("Type your message...")

if user_input and use_local:
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.chat_message("user", avatar="🙂").write(user_input)

    with st.chat_message("assistant", avatar="🤖"):

        url = f"http://localhost:{lm_port}/v1/models"
        try:
            # Get list of available models
            response = requests.get(url).json()
            model_list = response.get("models", [])
            if not model_list:
                st.error("❌ No models found in LM Studio. Load a model first.")
                st.stop()
            # Use the first model automatically
            model_name = model_list[0]["name"]
        except Exception:
            st.error("❌ Cannot reach LM Studio API. Make sure server is running.")
            st.stop()

        # Prepare chat payload
        payload = {
            "model": model_name,
            "messages": st.session_state.messages,
            "temperature": temperature
        }

        bot_reply = ""
        placeholder = st.empty()

        try:
            response = requests.post(f"http://localhost:{lm_port}/v1/chat/completions", json=payload).json()
            bot_reply = response["choices"][0]["message"]["content"]

            # Simulate streaming
            for i in range(len(bot_reply)):
                placeholder.markdown(bot_reply[:i+1])
                time.sleep(0.01)

        except Exception:
            st.error("❌ LM Studio is not running or not responding at the specified port.")
            st.stop()

        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
