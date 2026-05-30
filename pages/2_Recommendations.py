import streamlit as st
import pandas as pd
import sqlite3

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()

st.title("🎯 AI Career & Subject Recommendations")

# 🚀 OPTIMIZATION: Cached database connection for fast loading
@st.cache_resource
def get_db_connection():
    return sqlite3.connect('ai_portal.db', check_same_thread=False)

db = get_db_connection()

# ==========================================
# 👨‍🏫 TEACHER VIEW (All Students)
# ==========================================
if st.session_state.role == "teacher":
    st.info("👨‍🏫 Teacher View: Displaying Top Recommendations for all students.")
    try:
        df = pd.read_sql("SELECT * FROM student_data", db)
        
        st.markdown("### 📊 Class Overview for Interventions")
        st.dataframe(df[['Student_ID', 'Student_Name', 'Domain', 'Subject', 'Score', 'Performance']])
        
        st.markdown("### 💡 Suggested Global Actions for Teachers")
        st.write("- 🔴 Organize doubt-clearing sessions for **Poor** performing students.")
        st.write("- 🟡 Provide advanced mock tests for **Average** students.")
        st.write("- 🟢 Refer **Excellent** students for direct placement drives.")
    except Exception as e:
        st.warning("Student performance data is not available yet to generate recommendations.")

# ==========================================
# 🎓 STUDENT VIEW (Personalized)
# ==========================================
elif st.session_state.role == "student":
    student_id = st.session_state.username
    st.info(f"🎓 Student View: Personalized AI Recommendations for {student_id}")
    
    try:
        query = "SELECT * FROM student_data WHERE Student_ID = ?"
        # 🛠️ BUG FIX: Removed int() so text-based usernames like 'Anit' work perfectly
        df = pd.read_sql(query, db, params=(student_id,))
        
        if not df.empty:
            score = df['Score'].values[0]
            subject = df['Subject'].values[0]
            domain = df['Domain'].values[0]
            
            col1, col2 = st.columns(2)
            col1.write(f"**Current Domain:** {domain}")
            col1.write(f"**Current Subject:** {subject}")
            col2.write(f"**Your Score:** {score}%")
            
            st.markdown("---")
            st.markdown("### 🤖 AI Personalized Action Plan:")
            
            if score >= 80:
                st.success("🌟 **Exceptional Performance!**")
                st.write("1. You have mastered the core concepts.")
                st.write(f"2. **Next Step:** Start preparing for high-value placement interviews in {domain}.")
                st.write("3. Focus on building real-world projects now.")
            elif score >= 50:
                st.warning("⚡ **Good, but needs improvement!**")
                st.write("1. You are doing okay, but you need to revise fundamental concepts.")
                st.write(f"2. **Next Step:** Take module-wise mock quizzes for {subject}.")
                st.write("3. Increase your daily study time by 1 hour.")
            else:
                st.error("🚨 **Needs Immediate Attention!**")
                st.write("1. Your score is currently below the acceptable threshold.")
                st.write(f"2. **Next Step:** Please re-watch the video tutorials for {subject}.")
                st.write("3. Consult your teacher for a 1-on-1 mentorship session.")
        else:
            st.warning("No academic performance data found for your profile yet.")
            
    except Exception as e:
        st.error("Database configuration error or missing student_data table.")