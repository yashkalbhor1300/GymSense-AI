import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="GymSense AI",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("💪 GymSense AI")
st.subheader("Your AI-powered personal gym coach")

st.markdown("""
Welcome to **GymSense AI**!

Your personal fitness assistant will help you:
- Track exercise repetitions.
- Monitor exercise posture.
- Analyze workout performance.
- Get AI-powered fitness guidance.
- Track your workout history.
""")

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Workouts", "0")

with col2:
    st.metric("Total Reps", "0")

with col3:
    st.metric("Active Sessions", "0")

st.divider()

st.info(
    "GymSense AI is initialized. "
    "Exercise detection will be implemented in the next phase."
)
