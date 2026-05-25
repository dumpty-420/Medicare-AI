"""Decision Agent - AI-powered healthcare analysis and recommendations."""
from typing import Dict, Any, Optional
from langsmith import traceable
from langchain_google_genai import ChatGoogleGenerativeAI
from agents.report_agent import (
    get_patient_summary, get_diagnosis_report,
    get_appointment_status, get_doctor_availability
)
from config.settings import get_settings
from config.logger import get_logger

logger = get_logger(__name__)


def get_llm() -> ChatGoogleGenerativeAI:
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.3
    )


def run_analysis(prompt: str) -> str:
    """Run LLM analysis on a given prompt."""
    llm = get_llm()
    response = llm.invoke(prompt)
    return response.content


@traceable(name="Analyze Patient Risk", tags=["decision", "patient-risk"])
def analyze_patient_risk(patient_id: str) -> Dict[str, Any]:
    """Analyze a patient's health risk based on diagnoses and prescriptions."""
    summary = get_patient_summary(patient_id)
    if 'error' in summary:
        return summary

    patient = summary['patient']
    diagnoses = summary['recent_diagnoses']
    prescriptions = summary['active_prescriptions']

    diagnoses_text = "\n".join([
        f"- {d['condition_name']} (Severity: {d['severity']}, Date: {d['diagnosis_date']})"
        for d in diagnoses
    ]) or "No recent diagnoses"

    prescriptions_text = "\n".join([
        f"- {p['medication_name']} {p['dosage']} {p['frequency']}"
        for p in prescriptions
    ]) or "No active prescriptions"

    prompt = f"""You are a senior medical AI assistant. Analyze the following patient profile and provide a risk assessment.

Patient: {patient['name']}, Age: {patient['age']}, Gender: {patient['gender']}, Blood Group: {patient['blood_group']}

Recent Diagnoses:
{diagnoses_text}

Active Prescriptions:
{prescriptions_text}

Provide:
1. Overall health risk level (LOW/MEDIUM/HIGH/CRITICAL)
2. Key risk factors identified
3. Recommended immediate actions
4. Suggested specialist referrals if needed
5. Lifestyle recommendations

Be concise, clinical, and actionable."""

    analysis = run_analysis(prompt)
    return {
        'patient_id': patient_id,
        'patient_name': patient['name'],
        'analysis': analysis,
        'diagnosis_count': len(diagnoses),
        'active_medications': len(prescriptions)
    }


@traceable(name="Recommend Doctor", tags=["decision", "doctor-recommendation"])
def recommend_doctor(symptoms: str, department: Optional[str] = None) -> Dict[str, Any]:
    """Recommend the best doctor based on symptoms."""
    doctors_data = get_doctor_availability(department)
    doctors = doctors_data['doctors'][:10]

    doctors_text = "\n".join([
        f"{i+1}. {d['name']} - {d['specialization']} - Rating: {d['rating']}/5 - "
        f"Experience: {d['experience_years']} years - Available: {d['availability']}"
        for i, d in enumerate(doctors)
    ]) or "No doctors available"

    prompt = f"""You are a medical triage AI assistant. A patient presents with the following symptoms:

Symptoms: {symptoms}

Available Doctors:
{doctors_text}

Based on the symptoms, recommend:
1. The most suitable doctor(s) from the list above
2. Urgency level (Routine/Urgent/Emergency)
3. Initial advice for the patient before the appointment
4. Any tests/investigations to prepare for

Be specific and reference the doctor names from the list."""

    analysis = run_analysis(prompt)
    return {
        'symptoms': symptoms,
        'analysis': analysis,
        'available_doctors': len(doctors)
    }


@traceable(name="Analyze Hospital Capacity", tags=["decision", "capacity"])
def analyze_hospital_capacity() -> Dict[str, Any]:
    """Analyze hospital bed capacity and provide recommendations."""
    from agents.report_agent import get_department_stats
    dept_stats = get_department_stats()
    appt_stats = get_appointment_status(days=7)

    dept_text = "\n".join([
        f"- {d['name']}: {d['available_beds']}/{d['total_beds']} beds available, {d['doctor_count']} doctors"
        for d in dept_stats['departments']
    ])

    prompt = f"""You are a hospital operations AI analyst. Analyze the current hospital capacity situation:

Department Bed Availability:
{dept_text}

Total Beds: {dept_stats['total_beds']}
Available Beds: {dept_stats['available_beds']}
Occupancy Rate: {dept_stats['occupancy_rate']}%

Recent Appointments (7 days):
- Total: {appt_stats['total_appointments']}
- Completion Rate: {appt_stats['completion_rate']}%
- Cancellation Rate: {appt_stats['cancellation_rate']}%

Provide:
1. Overall capacity assessment
2. Departments under stress (if any)
3. Recommendations to optimize bed utilization
4. Staffing recommendations
5. Patient flow improvement suggestions"""

    analysis = run_analysis(prompt)
    return {
        'occupancy_rate': dept_stats['occupancy_rate'],
        'available_beds': dept_stats['available_beds'],
        'analysis': analysis
    }


@traceable(name="Generate Treatment Insights", tags=["decision", "treatment"])
def generate_treatment_insights(condition: str) -> Dict[str, Any]:
    """Generate insights about a specific medical condition's treatment patterns."""
    diag_report = get_diagnosis_report()

    prompt = f"""You are a clinical insights AI assistant for a hospital management system.

Analyze treatment patterns and provide insights for: {condition}

Context - Hospital's top diagnoses: {list(diag_report.get('top_conditions', {}).keys())[:5]}

Provide:
1. Standard treatment protocol overview for {condition}
2. Key medications typically prescribed
3. Expected recovery timeline
4. Patient monitoring recommendations
5. Red flag symptoms requiring immediate attention
6. Preventive measures and patient education points

Keep it practical and medically accurate."""

    analysis = run_analysis(prompt)
    return {
        'condition': condition,
        'analysis': analysis
    }
