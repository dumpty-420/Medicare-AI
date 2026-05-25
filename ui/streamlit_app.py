"""Streamlit web interface for MediCare AI."""
import os
import sys
import uuid
import streamlit as st
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGCHAIN_PROJECT", "MediCare-AI")

from agents.coordinator import process_query
from agents.report_agent import (
    get_patient_summary, get_appointment_status,
    get_department_stats, get_diagnosis_report
)

st.set_page_config(
    page_title="MediCare AI",
    page_icon="🏥",
    layout="wide"
)

st.markdown("""
<style>
.main-header { font-size: 2rem; font-weight: bold; color: #1e88e5; }
.metric-card { background: #f0f4f8; padding: 1rem; border-radius: 8px; margin: 0.5rem 0; }
</style>
""", unsafe_allow_html=True)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Sidebar
with st.sidebar:
    st.markdown("## 🏥 MediCare AI")
    st.caption("Healthcare & Patient Management")
    st.divider()

    st.subheader("📊 Quick Stats")
    try:
        dept_stats = get_department_stats()
        appt_stats = get_appointment_status(days=30)
        patient_stats = get_patient_summary()

        st.metric("Total Patients", patient_stats.get('total_patients', 0))
        st.metric("Available Beds", dept_stats.get('available_beds', 0))
        st.metric("Occupancy Rate", f"{dept_stats.get('occupancy_rate', 0)}%")
        st.metric("Appointments (30d)", appt_stats.get('total_appointments', 0))
    except Exception as e:
        st.warning("Connect to database to see stats")

    st.divider()
    st.subheader("⚡ Quick Queries")
    quick_queries = [
        "Show patient statistics",
        "Department bed availability",
        "High severity diagnoses",
        "Show all doctors",
        "Appointment completion rate",
        "Analyze hospital capacity",
    ]
    for q in quick_queries:
        if st.button(q, use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": q})
            with st.spinner("Processing..."):
                response = process_query(q, st.session_state.session_id)
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Built with LangGraph + Gemini AI")

# Main content
st.markdown('<div class="main-header">🏥 MediCare AI — Healthcare Assistant</div>', unsafe_allow_html=True)
st.caption("Ask about patients, appointments, diagnoses, doctors, or hospital capacity.")
st.divider()

# Chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask about patients, appointments, diagnoses, doctors..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            response = process_query(prompt, st.session_state.session_id)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
