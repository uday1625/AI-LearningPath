import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()

st.title("⚠️ Academic Risk Analysis")

# 🚀 OPTIMIZATION: Cached database connection
@st.cache_resource
def get_db_connection():
    return sqlite3.connect('ai_portal.db', check_same_thread=False)

db = get_db_connection()

# ==========================================
# 👨‍🏫 TEACHER VIEW (Global Risk)
# ==========================================
if st.session_state.role == "teacher":
    st.info("👨‍🏫 Teacher View: Identifying High-Risk Students globally.")
    try:
        df = pd.read_sql("SELECT * FROM student_data", db)
        
        # Risk criteria: Score < 40 or Efficiency is very low
        high_risk_df = df[(df['Score'] < 40) | (df['Efficiency'] < 0.3)]
        
        col1, col2 = st.columns([1, 2])
        with col1:
            st.metric("🚨 Total High-Risk Students", len(high_risk_df))
            st.metric("✅ Safe Students", len(df) - len(high_risk_df))
        
        with col2:
            risk_counts = pd.DataFrame({
                "Category": ["High Risk", "Safe Zone"],
                "Count": [len(high_risk_df), len(df) - len(high_risk_df)]
            })
            fig = px.pie(risk_counts, names="Category", values="Count", hole=0.4,
                         color="Category", color_discrete_map={"High Risk":"#ff4b4b", "Safe Zone":"#00cc66"})
            st.plotly_chart(fig, use_container_width=True)
            
        st.markdown("### 📋 Students Requiring Immediate Attention")
        st.dataframe(high_risk_df[['Student_ID', 'Student_Name', 'Subject', 'Score', 'Efficiency', 'Performance']])
    except Exception as e:
        st.warning("Student performance data is not available yet.")

# ==========================================
# 🎓 STUDENT VIEW (Personal Risk Profile)
# ==========================================
elif st.session_state.role == "student":
    student_id = st.session_state.username
    st.info("🎓 Student View: Your Personal Risk Profile")
    
    try:
        query = "SELECT * FROM student_data WHERE Student_ID = ?"
        # 🛠️ BUG FIX: Removed int() here so text usernames work properly
        df = pd.read_sql(query, db, params=(student_id,))
        
        if not df.empty:
            score = df['Score'].values[0]
            eff = df['Efficiency'].values[0]
            
            # Student specific logic
            is_at_risk = (score < 40) or (eff < 0.3)
            
            st.markdown("### 🚦 Your Current Status:")
            if is_at_risk:
                st.error("🚨 **HIGH RISK ALERT**")
                st.write("Your academic profile is currently flagged as **High Risk** due to low scores or poor study efficiency.")
                st.write("👉 **Action Required:** Please consult your course mentor immediately to improve your learning strategy.")
            else:
                st.success("✅ **SAFE ZONE**")
                st.write("Your academic profile is healthy. You are not in the risk category. Keep up the good work!")
                
            st.markdown("---")
            st.markdown("### 📊 Your Metrics Breakdown:")
            st.write(f"- **Your Current Score:** `{score}%` *(Scores below 40% are flagged)*")
            st.write(f"- **Your Study Efficiency:** `{eff}` *(Efficiency below 0.3 is flagged)*")
        else:
            st.warning("No academic data found for your profile yet.")
    except Exception as e:
        st.error("Database error or missing student_data table.")