import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.title("🚀 Career Readiness Breakdown")
df = pd.read_csv('dataset/students.csv')

student_id = st.selectbox("Select Student for Readiness Score", df['Student_ID'].unique())
s_data = df[df['Student_ID'] == student_id]

avg_data = s_data.mean(numeric_only=True)

# Readiness Algorithm calculation
score_weight = (avg_data['Score']/100) * 40
progress_weight = (avg_data['Progress_Percentage']/100) * 35
efficiency_weight = min((avg_data['Efficiency']/5)*25, 25) 
final_score = score_weight + progress_weight + efficiency_weight

category = "Placement Ready" if final_score >= 80 else ("Intermediate" if final_score >= 50 else "Beginner")
color = "green" if final_score >= 80 else ("orange" if final_score >= 50 else "red")

col1, col2 = st.columns([1, 1])

with col1:
    fig = go.Figure(go.Indicator(
        mode = "number+gauge", value = final_score, title = {'text': f"Level: {category}"},
        gauge = {'axis': {'range': [0, 100]}, 'bar': {'color': color}}
    ))
    fig.update_layout(template="plotly_dark", margin=dict(t=50, b=0, l=0, r=0))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 🧮 How is this calculated?")
    st.write("The readiness score is a weighted combination of:")
    st.write(f"- **Exam Scores (40%):** You scored {score_weight:.1f}/40")
    st.write(f"- **Course Progress (35%):** You scored {progress_weight:.1f}/35")
    st.write(f"- **Learning Efficiency (25%):** You scored {efficiency_weight:.1f}/25")

st.markdown("---")
st.markdown("### 📚 Subject Impact Analysis")
st.write("Here is how your specific subjects are impacting this score:")

strong = s_data[s_data['Score'] >= 70]['Subject'].tolist()
weak = s_data[s_data['Score'] < 70]['Subject'].tolist()

if strong:
    st.success(f"💪 **Boosting your score:** {', '.join(strong)}")
if weak:
    st.error(f"⚓ **Dragging your score down:** {', '.join(weak)}")