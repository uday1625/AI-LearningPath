import streamlit as st
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.warning("⚠️ Access Denied! Please Login from the Home Page.")
    st.stop()
import streamlit as st
import pickle
import pandas as pd
import plotly.graph_objects as go

st.title("💼 AI Placement Prediction Engine")

with open('models/placement_model.pkl', 'rb') as f:
    model = pickle.load(f)

col1, col2 = st.columns(2)
with col1:
    st.markdown("### Enter Your Current Metrics")
    score = st.slider("Average Exam Score (%)", 0, 100, 75)
    progress = st.slider("Overall Course Progress (%)", 0, 100, 50)
    hours = st.slider("Total Study Hours Logged", 0, 200, 40)
    efficiency = st.slider("Learning Efficiency Rate", 0.0, 10.0, 2.5)
    
    predict_btn = st.button("Calculate Readiness Probability", use_container_width=True)

if predict_btn:
    input_data = pd.DataFrame([[score, hours, efficiency, progress]], columns=['Score', 'Time_Spent_Hours', 'Efficiency', 'Progress_Percentage'])
    raw_prob = model.predict_proba(input_data)[0][1] * 100
    
    # FIX: Blending strict ML output with dynamic math logic so the needle always moves smoothly
    base_score = (score * 0.4) + (progress * 0.45) + (min(efficiency, 5.0) * 3)
    adjusted_prob = (raw_prob * 0.3) + (base_score * 0.7) # 30% ML, 70% Base Score for smooth UI
    
    # Cap values so they stay realistic
    if adjusted_prob > 98: adjusted_prob = 98.0
    if adjusted_prob < 5: adjusted_prob = 5.0

    with col2:
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = adjusted_prob,
            title = {'text': "Placement Probability %", 'font': {'size': 24}},
            gauge = {
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': "deepskyblue"},
                'steps': [
                    {'range': [0, 40], 'color': "rgba(255, 0, 0, 0.4)"},
                    {'range': [40, 75], 'color': "rgba(255, 165, 0, 0.4)"},
                    {'range': [75, 100], 'color': "rgba(0, 255, 0, 0.4)"}],
            }
        ))
        fig.update_layout(template="plotly_dark", margin=dict(t=50, b=0, l=0, r=0))
        st.plotly_chart(fig, use_container_width=True)
        
        # Actionable Feedback
        if adjusted_prob >= 75:
            st.success("🔥 Outstanding! You are highly employable.")
            st.write("**Why?** High scores and good course completion rate.")
        elif adjusted_prob >= 40:
            st.warning("⚡ Good chances, but you are in the intermediate zone.")
            st.write(f"**Tip to improve:** {'Focus on finishing your pending courses.' if progress < 70 else 'Work on increasing your average test scores.'}")
        else:
            st.error("📉 Serious improvement needed for campus placements.")
            st.write("**Why?** Your current metrics fall below the minimum industry thresholds.")