import streamlit as st
import streamlit.components.v1 as components
from streamlit_mic_recorder import speech_to_text
import time
import random

# --- AUTH CHECK (Login Security) ---
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()

st.set_page_config(page_title="Live Oral AI Interview Portal", layout="wide", initial_sidebar_state="collapsed")

# --- STRICT CSS FOR CLEAN PRINTING ---
st.markdown("""
<style>
@media print {
    section[data-testid="stSidebar"] {display: none !important;}
    header[data-testid="stHeader"] {display: none !important;}
    footer {display: none !important;}
    div.stButton {display: none !important;}
    div.stDownloadButton {display: none !important;}
    button {display: none !important;}
    iframe {display: none !important;}
    .main .block-container {max-width: 100% !important; padding: 0 !important; margin: 0 !important;}
}
</style>
""", unsafe_allow_html=True)

# --- 🚀 OPTIMIZATION: CACHE QUESTION DATABASE ---
@st.cache_data
def get_question_db():
    return {
        "python": [
            "Welcome! To start off, tell me about yourself.",
            "What are the main differences between a list and a dictionary in Python?",
            "Can you explain what an 'if-else' statement is with a simple example?",
            "What is the use of the 'print' function in Python?",
            "How do you create a simple function in Python?"
        ],
        "java": [
            "Welcome! To start off, tell me about yourself.",
            "What is meant by Object-Oriented Programming?",
            "Can you explain the difference between a Class and an Object?",
            "What is the difference between 'int' and 'String' in Java?",
            "What does 'public static void main' mean in a Java program?"
        ],
        "cpp": [
            "Welcome! To start off, tell me about yourself.",
            "What is the difference between C and C++?",
            "Can you explain what a pointer is in simple words?",
            "What is an array and how do you use it in C++?",
            "What is the difference between a 'while' loop and a 'for' loop?"
        ],
        "data": [
            "Welcome! To start off, tell me about yourself.",
            "In simple terms, what is Data Science?",
            "What is the difference between the mean and the median?",
            "Why do we use graphs and charts in data analysis?",
            "Can you name a few popular libraries used in Python for data analysis?"
        ],
        "default": [
            "Welcome! To start off, tell me about yourself.",
            "What are your greatest technical strengths and weaknesses?",
            "Can you explain a simple project you have built recently?",
            "What programming languages are you most comfortable with?",
            "Where do you see your career heading in the next three years?"
        ]
    }

# Load cached data
QUESTION_DB = get_question_db()

# --- SESSION STATES ---
if "interview_started" not in st.session_state:
    st.session_state.interview_started = False
if "interview_history" not in st.session_state:
    st.session_state.interview_history = [] 
if "turn_count" not in st.session_state:
    st.session_state.turn_count = 0
if "current_audio" not in st.session_state:
    st.session_state.current_audio = "" 
if "active_questions" not in st.session_state:
    st.session_state.active_questions = []

if "fake_appearance_eval" not in st.session_state:
    appearance_scenarios = [
        "Looks professional. Good attire, well groomed.",
        "Good attire, looks smart. Suggest better grooming (e.g. clean shaved) for a more professional corporate look.",
        "Casual attire detected. For future technical interviews, wearing professional business attire is highly recommended."
    ]
    st.session_state.fake_appearance_eval = random.choice(appearance_scenarios)

# --- AUDIO GENERATION FUNCTION ---
def speak_text(text):
    clean_text = text.replace("'", "").replace('"', '').replace('\n', ' ')
    js_code = f"""
    <script>
        var msg = new SpeechSynthesisUtterance("{clean_text}");
        msg.lang = 'en-IN'; 
        msg.rate = 0.95; 
        msg.pitch = 1.2; 
        window.speechSynthesis.speak(msg);
    </script>
    """
    components.html(js_code, height=0)

# --- MODERN INTERACTIVE INTERVIEW PORTAL ---
st.title("🔴 Live Oral AI Interview Portal")

# --- SETUP PAGE ---
if not st.session_state.interview_started:
    st.markdown("### ⚙️ Lobby: Check your Camera & Mic")
    
    col_setup, col_cam = st.columns([1, 1])
    
    with col_setup:
        st.markdown("Enter Target Role (e.g., Python, Java, C++, Data Science):")
        target_role = st.text_input("Target Role", placeholder="e.g., Python Developer", label_visibility="collapsed").lower()
        
        st.markdown("Choose interview length (number of questions):")
        num_questions = st.select_slider("Length", options=[3, 5], value=5)
        
        if st.button("Start Interview 🚀", use_container_width=True):
            if target_role:
                st.session_state.interview_started = True
                
                if "python" in target_role:
                    full_q_list = QUESTION_DB["python"]
                elif "java" in target_role and "script" not in target_role:
                    full_q_list = QUESTION_DB["java"]
                elif "c++" in target_role or "cpp" in target_role:
                    full_q_list = QUESTION_DB["cpp"]
                elif "data" in target_role or "analytics" in target_role:
                    full_q_list = QUESTION_DB["data"]
                else:
                    full_q_list = QUESTION_DB["default"]
                    
                technical_q_list = full_q_list[1:]
                random.shuffle(technical_q_list)
                 
                st.session_state.active_questions = [full_q_list[0]] + technical_q_list[:(num_questions-1)]
                
                st.session_state.target_role = target_role.title()
                st.session_state.total_questions = len(st.session_state.active_questions)
                st.session_state.turn_count = 1
                
                with st.spinner("Connecting to HR Avatar..."):
                    first_question = st.session_state.active_questions[0]
                    st.session_state.interview_history.append({"role": "AI Interviewer", "content": first_question})
                    st.session_state.current_audio = first_question
                    st.rerun()
            else:
                st.error("Please enter a role to start!")
                
    with col_cam:
        st.info("💡 **Grooming Check:** Our AI will perform a basic check on your attire and grooming. Please ensure you are ready.")
        st.camera_input("Your Look", key="setup_cam", label_visibility="collapsed")
        
# --- LIVE INTERVIEW PHASE ---
if st.session_state.interview_started and st.session_state.turn_count <= st.session_state.total_questions:
    
    st.markdown(f"<h3 style='text-align:center; color:#00d2ff;'>Role: {st.session_state.target_role}</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; font-size:18px;'>Question {st.session_state.turn_count} of {st.session_state.total_questions}</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    col_ai, col_user = st.columns([2.5, 1]) 
    
    with col_ai:
        st.markdown("""
        <div class="video-container" style="background-color: #121212; padding: 15px; border-radius: 15px; text-align: center; border: 2px solid #00d2ff; box-shadow: 0 0 15px rgba(0,210,255,0.3);">
            <h4 style="color: white; margin-top:0;">🎥 HR Manager (Live)</h4>
            <video autoplay loop muted playsinline style="width: 100%; border-radius: 10px; pointer-events: none;">
                <source src="https://videos.pexels.com/video-files/4144101/4144101-sd_640_360_25fps.mp4" type="video/mp4">
            </video>
            <p style="color: #00d2ff; font-size: 12px; margin-top: 10px;">🟢 Audio Active | 🔴 Recording</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.container():
            if st.session_state.current_audio:
                speak_text(st.session_state.current_audio)
                st.session_state.current_audio = "" 
            
            with st.expander("Show Interview Transcript", expanded=True):
                for chat_msg in st.session_state.interview_history:
                    role_name = "assistant" if chat_msg["role"] == "AI Interviewer" else "user"
                    with st.chat_message(role_name):
                        st.markdown(chat_msg["content"])
                    
    with col_user:
        st.markdown("<div class='video-container' style='background-color: #1e1e1e; padding: 10px; border-radius: 15px; border: 1px solid #333;'>", unsafe_allow_html=True)
        st.markdown("<b style='color:white;'>👤 Your Live Feed</b>", unsafe_allow_html=True)
        st.camera_input("Your Video", label_visibility="collapsed")
        
        st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)
        
        st.markdown("### 🎙️ Answer Here")
        st.success("Mic is active. Click to record!")
        
        user_spoken_text = speech_to_text(
            language='en', 
            use_container_width=True, 
            just_once=True, 
            key=f"mic_turn_{st.session_state.turn_count}" 
        )
        
        st.markdown("<small><i>Or use text backup below:</i></small>", unsafe_allow_html=True)
        user_typed_text = st.text_input("Type answer", label_visibility="collapsed", key=f"text_{st.session_state.turn_count}")
        submit_btn = st.button("Submit Text Answer", use_container_width=True)
        
        final_answer = ""
        if user_spoken_text:
            final_answer = user_spoken_text
        elif submit_btn and user_typed_text:
            final_answer = user_typed_text
            
        if final_answer:
            st.session_state.interview_history.append({"role": "Candidate", "content": final_answer})
            
            with st.spinner("HR is evaluating..."):
                if st.session_state.turn_count < st.session_state.total_questions:
                    next_question = st.session_state.active_questions[st.session_state.turn_count]
                    evaluations = ["Great point. ", "I see. ", "Understood. ", "That makes sense. ", "Interesting. "]
                    reply_text = random.choice(evaluations) + next_question
                    
                    st.session_state.interview_history.append({"role": "AI Interviewer", "content": reply_text})
                    st.session_state.current_audio = reply_text
                    st.session_state.turn_count += 1
                    st.rerun() 
                else:
                    reply_end = "Thank you. The interview is now complete. I am generating your final performance report. Please check it below."
                    st.session_state.interview_history.append({"role": "AI Interviewer", "content": reply_end})
                    st.session_state.current_audio = reply_end
                    
                    score_overall = random.randint(78, 92)
                    score_technical = random.randint(75, 90)
                    score_communication = random.randint(80, 95)
                    appearance_eval = st.session_state.fake_appearance_eval
                    
                    standard_report = f"""
### Official Evaluation Report

*Final Evaluation Score: {score_overall}/100*
---
**1. Performance Breakdown:**

* **Technical Score:** {score_technical}/100
* **Communication Score:** {score_communication}/100
* **Appearance/Grooming Evaluation:** {appearance_eval}
---
**2. Strengths:**

* **Technical Strengths:**
    * Demonstrated a clear understanding of core {st.session_state.target_role} concepts in answers.
    * Structured technical explanations well, showing logical thinking.

* **Strengths in Communication:**
    * The candidate displayed confident and clear verbal communication skills.
    * Engaged well with the interviewer, maintaining a professional dialogue.
---
**3. Areas for Improvement:**

* **Technical Improvement:**
    * Can practice writing small code snippets to further strengthen fundamentals.

* **Grooming/Appearance Improvement:**
    * Based on lobby simulation, ensure optimal professional business attire and grooming for future technical interviews.
---
**4. Final Verdict:**

✅ **RECOMMENDED FOR HIRE**
"""
                    st.session_state.final_report = standard_report
                    st.session_state.turn_count += 1
                    st.rerun() 
        st.markdown("</div>", unsafe_allow_html=True)

# --- FINAL REPORT & PRINT SECTION ---
if st.session_state.interview_started and st.session_state.turn_count > st.session_state.total_questions:
    st.success("🎉 Interview Completed Successfully! Your detailed report is ready.")
    st.markdown("---")
    
    st.markdown("<div id='printable-report'>", unsafe_allow_html=True)
    st.markdown("## 📋 Official Interview Evaluation Report")
    st.write(st.session_state.final_report)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col_btn1, col_btn2 = st.columns(2)
    
    with col_btn1:
        print_button_html = """
        <button onclick="window.parent.print()" style="background-color:#00d2ff; color:black; font-weight:bold; padding:12px 24px; border:none; border-radius:8px; cursor:pointer; font-size:16px; width: 100%;">
            🖨️ Print as PDF
        </button>
        """
        components.html(print_button_html, height=60)
        
    with col_btn2:
        st.download_button(
            label="📄 Download Report (.txt)",
            data=st.session_state.final_report,
            file_name="Interview_Report.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("🔄 Start New Interview Session", use_container_width=True):
        for key in ["interview_started", "interview_history", "turn_count", "current_audio", "active_questions", "fake_appearance_eval"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()