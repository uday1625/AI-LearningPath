import streamlit as st
import sqlite3
import pandas as pd
from werkzeug.security import generate_password_hash

# --- SECURITY CHECK ---
# Ensure only teachers can access this page
if "role" not in st.session_state or st.session_state.role != "teacher":
    st.error("⚠️ Access Denied! Only Teachers/Admins can access this page.")
    st.stop()

st.title("⚙️ Manage Users (CRUD Operations)")

def get_db():
    return sqlite3.connect('ai_portal.db')

# Create Tabs for C, R, U, D
tab1, tab2, tab3, tab4 = st.tabs(["Create (Add)", "Read (View)", "Update", "Delete"])

# ==========================================
# 1. CREATE (Add New Student/Teacher)
# ==========================================
# ==========================================
# 1. CREATE (Add New Student/Teacher)
# ==========================================
with tab1:
    st.subheader("Add New User")
    
    # Role selection ko form se bahar rakha h taki UI dynamic rahe
    new_role = st.selectbox("Select Role to Add", ["student", "teacher"])
    
    with st.form("add_user_form"):
        st.markdown(f"### Enter {new_role.capitalize()} Credentials")
        new_user = st.text_input("Username (Login ID)")
        new_pass = st.text_input("Password", type="password")
        
        # Agar student hai, toh uski extra details mango
        if new_role == "student":
            st.markdown("### 🎓 Student Profile Details")
            full_name = st.text_input("Full Name")
            degree = st.text_input("Degree/Branch (e.g., B.Tech CSE)")
            skills = st.text_input("Current Skills (Comma separated, e.g., Python, SQL)")
            target_role = st.text_input("Target Career Role (e.g., Data Analyst, SDE)")
            
        submit_add = st.form_submit_button(f"Add {new_role.capitalize()}", type="primary")
        
        if submit_add and new_user and new_pass:
            try:
                conn = get_db()
                c = conn.cursor()
                hashed_pw = generate_password_hash(new_pass)
                
                # 1. Dono roles ke liye user account banao
                c.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", 
                          (new_user.strip(), hashed_pw, new_role))
                
                # 2. Agar student hai, toh uski profile details bhi save karo
                if new_role == "student":
                    c.execute('''INSERT INTO student_profiles 
                                 (username, full_name, degree, current_skills, target_role) 
                                 VALUES (?, ?, ?, ?, ?)''', 
                              (new_user.strip(), full_name, degree, skills, target_role))
                
                conn.commit()
                st.success(f"✅ {new_role.capitalize()} '{new_user}' added successfully with details!")
            except sqlite3.IntegrityError:
                st.error("⚠️ Username already exists! Try a different one.")
            finally:
                conn.close()

# ==========================================
# 2. READ (View All Users)
# ==========================================
with tab2:
    st.subheader("All Registered Users")
    conn = get_db()
    # Hum password hash nahi nikalenge security ke liye
    df = pd.read_sql_query("SELECT id, username, role FROM users", conn)
    conn.close()
    
    # st.dataframe se tabular format mein data dikhayenge
    st.dataframe(df, use_container_width=True, hide_index=True)

# ==========================================
# 3. UPDATE (Change Role)
# ==========================================
with tab3:
    st.subheader("Update User Role")
    if not df.empty:
        update_user = st.selectbox("Select User to Update", df['username'])
        # Current role nikalne ke liye
        current_role = df[df['username'] == update_user]['role'].values[0]
        
        new_role_update = st.selectbox(
            "New Role", 
            ["student", "teacher"], 
            index=0 if current_role == "student" else 1,
            key="update_role"
        )
        
        if st.button("Update Role"):
            conn = get_db()
            c = conn.cursor()
            c.execute("UPDATE users SET role = ? WHERE username = ?", (new_role_update, update_user))
            conn.commit()
            conn.close()
            st.success(f"✅ Role for '{update_user}' updated to {new_role_update}!")
            st.rerun() # UI refresh karne ke liye

# ==========================================
# 4. DELETE (Remove a User)
# ==========================================
with tab4:
    st.subheader("Delete User")
    if not df.empty:
        del_user = st.selectbox("Select User to Delete", df['username'], key="del_user")
        
        # Khud ko delete karne se rokne ka logic
        if del_user == st.session_state.username:
            st.warning("⚠️ You cannot delete your own active admin account.")
        else:
            if st.button("Delete User", type="primary"):
                conn = get_db()
                c = conn.cursor()
                c.execute("DELETE FROM users WHERE username = ?", (del_user,))
                conn.commit()
                conn.close()
                st.success(f"🗑️ User '{del_user}' deleted permanently!")
                st.rerun() # UI refresh karne ke liye