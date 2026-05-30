import streamlit as st
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted
import time

# --- AUTH CHECK (Login Security) ---
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()

st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

st.title("🤖 Chat and Learn")
st.markdown("Ask me anything! Whether it's coding doubts, career advice, or explaining complex ML topics.")

# --- 🚀 OPTIMIZATION: CACHE GEMINI MODEL SETUP ---
# Yeh function ab sirf ek baar chalega, har message par nahi
@st.cache_resource
def load_gemini_model():
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
    return genai.GenerativeModel('gemini-2.5-flash-lite')

try:
    model = load_gemini_model()
except Exception as e:
    st.error(f"Error connecting to Google API. Please check your API Key. Details: {e}")
    st.stop()

# --- INITIALIZE CHAT SESSION ---
if "chatbot_history" not in st.session_state:
    st.session_state.chatbot_history = []
    
if "chatbot_session" not in st.session_state:
    st.session_state.chatbot_session = model.start_chat(history=[])

# Display existing chat messages
for message in st.session_state.chatbot_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- CRASH-PROOF API CALL HELPER ---
def safe_send_chat_message(chat_session, prompt_text):
    try:
        response = chat_session.send_message(prompt_text)
        return response.text
    except ResourceExhausted:
        st.warning("⏳ Google API speed limit reached. Auto-retrying in 15 seconds...")
        time.sleep(15)
        try:
            response = chat_session.send_message(prompt_text)
            return response.text
        except ResourceExhausted:
            st.error("⚠️ Free Tier Limit Maxed Out. Please wait exactly 1 minute before sending another message.")
            return None
    except Exception as e:
        st.error(f"System Error: Cannot connect to AI ({e}).")
        return None

# --- CHAT INPUT & LOGIC ---
if prompt := st.chat_input("E.g., What should I learn after React in MERN Stack?"):
    
    # Show user message
    st.chat_message("user").markdown(prompt)
    st.session_state.chatbot_history.append({"role": "user", "content": prompt})

    # Show AI response with loading spinner
    with st.spinner("AI is thinking..."):
        response_text = safe_send_chat_message(st.session_state.chatbot_session, prompt)
        
        if response_text:
            with st.chat_message("assistant"):
                st.markdown(response_text)
            st.session_state.chatbot_history.append({"role": "assistant", "content": response_text})
            
# --- CLEAR CHAT BUTTON ---
if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.chatbot_history = []
    st.session_state.chatbot_session = model.start_chat(history=[])
    st.rerun()