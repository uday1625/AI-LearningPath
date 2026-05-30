import streamlit as st
import sqlite3
import random
from werkzeug.security import check_password_hash, generate_password_hash
import pandas as pd
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="AI Learning Portal", page_icon="🚀", layout="wide")

# --- SESSION STATE INITIALIZATION ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None

# CAPTCHA ke liye random numbers generate karo
if "captcha_n1" not in st.session_state:
    st.session_state.captcha_n1 = random.randint(1, 10)
    st.session_state.captcha_n2 = random.randint(1, 10)

# --- DATABASE CONNECTION & INITIALIZATION ---
def get_db():
    conn = sqlite3.connect('ai_portal.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# 🚀 OPTIMIZATION: Cache resource lagaya hai
@st.cache_resource 
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Login Details Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # 2. Student Details Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_profiles (
            username TEXT PRIMARY KEY,
            full_name TEXT,
            degree TEXT,
            current_skills TEXT,
            target_role TEXT,
            FOREIGN KEY(username) REFERENCES users(username) ON DELETE CASCADE
        )
    ''')
    
    # 3. Cloud deployment safety: Default teacher
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        default_password = generate_password_hash("admin123")
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("teacher_admin", default_password, "teacher")
        )
        print("Default teacher_admin account created!")
    
    # ==========================================
    # 4. 🔴 NAYA CODE: Load CSV into Cloud Database
    # ==========================================
    try:
        # Check karte hain ki student_data table pehle se hai ya nahi
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='student_data'")
        if cursor.fetchone() is None:
            # Agar table nahi hai, toh CSV se data load kar lo
            if os.path.exists('dataset/students.csv'):
                df = pd.read_csv('dataset/students.csv')
                # Data ko database mein push kar do
                df.to_sql('student_data', conn, if_exists='replace', index=False)
                print("✅ CSV data loaded into Cloud Database successfully!")
            else:
                print("⚠️ dataset/students.csv file not found!")
    except Exception as e:
        print(f"Error loading CSV to DB: {e}")
        
    conn.commit()
    conn.close()

# App start hote hi database check/create karo
init_db()

# ==========================================
# 🗺️ DYNAMIC NAVIGATION SETUP
# ==========================================

# 1. Dashboards
teacher_dash = st.Page("pages/1_Dashboard.py", title="Global Dashboard", icon="👨‍🏫")
student_dash = st.Page("pages/1_Dashboard.py", title="My Dashboard", icon="🎓")

try:
    # 2. Teacher & Student Shared Pages
    page_2 = st.Page("pages/2_Recommendations.py", title="Recommendations", icon="🎯")
    page_4 = st.Page("pages/4_Risk_Analysis.py", title="Risk Analysis", icon="⚠️")
    
    # 3. Teacher-Only Extra Pages 
    page_3 = st.Page("pages/3_Placement_Prediction.py", title="Placement Prediction", icon="🔮")
    page_5 = st.Page("pages/5_Career_Readiness.py", title="Career Readiness", icon="🚀")
    page_9 = st.Page("pages/9_Manage_Users.py", title="Manage Users", icon="⚙️")
    
    # 4. Common AI Tools 
    page_6 = st.Page("pages/6_Resume_Analyzer.py", title="AI Resume Analyzer", icon="📄")
    page_7 = st.Page("pages/7_AI_Chatbot.py", title="AI Chatbot", icon="🤖")
    page_8 = st.Page("pages/8_AI_Interview.py", title="AI Interview Portal", icon="💼")
    
except Exception as e:
    st.error("⚠️ File Not Found! Check file names in your 'pages' folder.")
    st.stop()

# --- ROUTING LOGIC ---
if not st.session_state.logged_in:
    nav_pages = [] 
else:
    if st.session_state.role == "teacher":
        # 👨‍🏫 TEACHER MENU
        nav_pages = [teacher_dash, page_2, page_3, page_4, page_5, page_6, page_7, page_9]
    else:
        # 🎓 STUDENT MENU
        nav_pages = [student_dash, page_2, page_4, page_6, page_7, page_8]

# Navigation Execution
if st.session_state.logged_in:
    pg = st.navigation(nav_pages)
    
    # Sidebar Profile Section
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"### 👤 User: {st.session_state.username}")
    st.sidebar.markdown(f"**Role:** {st.session_state.role.upper()}")
    
    if st.sidebar.button("Logout 🚪", type="primary", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.username = None
        st.rerun()
        
    pg.run()

# ==========================================
# 🔑 LOGIN SCREEN UI (WITH CAPTCHA)
# ==========================================
if not st.session_state.logged_in:
    st.markdown("<h1 style='text-align: center;'>🔐 AI Learning Path Portal</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Enter your Teacher Admin ID or Student ID to continue</p>", unsafe_allow_html=True)
    
    st.write("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("Sign In")
        log_username = st.text_input("Username (e.g., teacher_admin OR any Student ID)")
        log_password = st.text_input("Password", type="password")
        
        # --- CAPTCHA UI ---
        st.markdown(f"**🤖 Anti-Bot Verification:** What is {st.session_state.captcha_n1} + {st.session_state.captcha_n2}?")
        user_captcha = st.text_input("Enter the result to prove you are human")
        
        if st.button("Login 🚀", use_container_width=True):
            # 1. Sabse pehle CAPTCHA verify karo
            try:
                correct_captcha = st.session_state.captcha_n1 + st.session_state.captcha_n2
                if int(user_captcha) != correct_captcha:
                    st.error("❌ Incorrect CAPTCHA! Please try again.")
                    # Naya CAPTCHA generate karo galat hone par
                    st.session_state.captcha_n1 = random.randint(1, 10)
                    st.session_state.captcha_n2 = random.randint(1, 10)
                    st.rerun()
                    
                else:
                    # 2. Agar CAPTCHA sahi hai, tabhi Database check karo
                    conn = get_db()
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM users WHERE username = ?", (log_username.strip(),))
                    user = cursor.fetchone()
                    
                    if user and check_password_hash(user['password_hash'], log_password):
                        st.session_state.logged_in = True
                        st.session_state.role = user['role']
                        st.session_state.username = user['username']
                        st.success("Login Successful!")
                        st.rerun()
                    else:
                        st.error("Invalid Credentials! Please try again.")
                        # Naya CAPTCHA generate karo security ke liye
                        st.session_state.captcha_n1 = random.randint(1, 10)
                        st.session_state.captcha_n2 = random.randint(1, 10)
                        
                    conn.close() 
            except ValueError:
                st.error("⚠️ Please enter a valid number in the CAPTCHA field.")
