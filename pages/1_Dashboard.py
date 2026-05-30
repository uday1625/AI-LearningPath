import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the main page.")
    st.stop()

st.title("📊 Performance Dashboard")

def get_db_connection():
    return sqlite3.connect('ai_portal.db', check_same_thread=False)

db = get_db_connection()

# ==========================================
# 👨‍🏫 TEACHER VIEW (Sees everything)
# ==========================================
if st.session_state.role == "teacher":
    st.success("Teacher Access Granted. Viewing global university metrics.")
    
    # Error handling incase student_data table doesn't exist yet
    try:
        df = pd.read_sql("SELECT * FROM student_data", db)
        
        if not df.empty:
            kpi1, kpi2, kpi3 = st.columns(3)
            kpi1.metric("Total Students Registered", len(df))
            kpi2.metric("Average Class Score", f"{df['Score'].mean():.1f}%")
            kpi3.metric("Most Popular Subject", df['Subject'].mode()[0])
            
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 📈 Time vs Score Analysis")
                fig_scatter = px.scatter(df, x="Time_Spent_Hours", y="Score", color="Performance", hover_data=["Student_Name", "Student_ID"])
                st.plotly_chart(fig_scatter, use_container_width=True)
                
            with col2:
                st.markdown("### 🥧 Overall Student Performance Categories")
                fig_pie = px.pie(df, names="Performance", hole=0.3, color_discrete_sequence=px.colors.qualitative.Pastel)
                st.plotly_chart(fig_pie, use_container_width=True)
                
            st.markdown("### 📋 Complete Live Student Database")
            st.dataframe(df)
    except Exception as e:
        st.warning("Student Performance data is not available yet.")

# ==========================================
# 🎓 STUDENT VIEW (Sees their profile + performance)
# ==========================================
elif st.session_state.role == "student":
    
    # 1. PEHLE STUDENT KI PROFILE DETAILS DIKHAO (Jo code tumne add karne bola tha)
    c = db.cursor()
    c.execute("SELECT * FROM student_profiles WHERE username = ?", (st.session_state.username,))
    profile_data = c.fetchone()
    
    if profile_data:
        st.markdown(f"## Welcome, {profile_data[1]}! 👋") # full_name
        
        col_prof1, col_prof2 = st.columns(2)
        with col_prof1:
            st.write(f"**🎓 Degree:** {profile_data[2]}")
        with col_prof2:
            st.write(f"**🎯 Target Role:** {profile_data[4]}")
            
        st.info(f"💡 **Current Skills:** {profile_data[3]}")
    else:
        st.markdown(f"## Welcome, {st.session_state.username}! 👋")
        st.warning("Your profile details are not updated yet. Please contact the Admin/Teacher.")

    st.markdown("---")
    st.info("📊 Displaying your academic performance metrics below:")
    
    # 2. FIR STUDENT KE PERFORMANCE CHARTS DIKHAO
    try:
        # Note: Tumhare original code mein int(st.session_state.username) tha. 
        # Agar username text hai (jaise 'uday123'), toh int() error dega. 
        # Isliye main isko normally pass kar raha hu.
        query = "SELECT * FROM student_data WHERE Student_ID = ?"
        my_data = pd.read_sql(query, db, params=(st.session_state.username,))
        
        if my_data.empty:
            st.warning("No performance records found for your Student ID in the database.")
        else:
            my_score = my_data['Score'].values[0]
            my_progress = my_data['Progress_Percentage'].values[0]
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Your Personal Score", f"{my_score}%")
            c2.metric("Your Academic Progress", f"{my_progress}%")
            c3.metric("Assigned Performance Tag", my_data['Performance'].values[0])
            
            st.markdown("---")
            
            col_stud1, col_stud2 = st.columns(2)
            with col_stud1:
                st.markdown("### 🥧 Course Completion Status")
                progress_df = pd.DataFrame({
                    "Status": ["Completed Portion", "Remaining Portion"],
                    "Percentage": [my_progress, 100 - my_progress]
                })
                fig_student_pie = px.pie(progress_df, names="Status", values="Percentage", hole=0.4, 
                                         color="Status", color_discrete_map={"Completed Portion":"#00d2ff", "Remaining Portion":"#ff4b4b"})
                st.plotly_chart(fig_student_pie, use_container_width=True)
                
            with col_stud2:
                st.markdown("### 📊 Metrics Grid")
                st.write(f"**Domain:** {my_data['Domain'].values[0]}")
                st.write(f"**Current Subject:** {my_data['Subject'].values[0]}")
                st.write(f"**Total Time Spent:** {my_data['Time_Spent_Hours'].values[0]} Hours")
                st.write(f"**Calculated Efficiency:** {my_data['Efficiency'].values[0]}")

            st.markdown("### 📋 Your Official Database Log Row")
            st.dataframe(my_data)
            
    except Exception as e:
         st.error("Performance database (student_data) is not configured properly yet.")