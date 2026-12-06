
import streamlit as st
from database.db import initialize_database

# Initialize database
initialize_database()

# Page configuration
st.set_page_config(
    page_title="ExamEase AI",
    page_icon="🎓",
    layout="wide"
)

# Application title
st.title("🎓 ExamEase AI")

st.subheader("Smart Examination Management System")

st.write(
    "A centralized platform for examination management, "
    "seating allocation and student assistance."
)

st.divider()

# Select portal
st.header("Choose Your Portal")

col1, col2 = st.columns(2)

with col1:
    st.subheader("👨‍💼 Administrator Portal")
    st.write(
        "Manage examinations, upload seating arrangements "
        "and validate student allocations."
    )

    if st.button("Open Administrator Portal", use_container_width=True):
        st.session_state["portal"] = "admin"

with col2:
    st.subheader("🎓 Student Portal")
    st.write(
        "Access your examination schedule and seating "
        "arrangement securely."
    )

    if st.button("Open Student Portal", use_container_width=True):
        st.session_state["portal"] = "student"

# Display selected portal
portal = st.session_state.get("portal")

if portal == "admin":
    st.divider()
    st.header("Administrator Portal")
    st.info("Administrator login will be implemented next.")

elif portal == "student":
    st.divider()
    st.header("Student Portal")
    st.info("PRN + OTP student login will be implemented next.")

st.divider()

st.caption("ExamEase AI | Examination Management System")
