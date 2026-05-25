"""LangChain tools for patient data operations."""
from langchain.tools import tool
from agents.report_agent import get_patient_summary, get_prescription_report
from config.logger import get_logger

logger = get_logger(__name__)


@tool
def get_patient_info(patient_id: str) -> str:
    """Get complete patient information including diagnoses and prescriptions.
    Use this when you need to look up a specific patient by their ID (e.g. PAT0001)."""
    result = get_patient_summary(patient_id=patient_id)
    if 'error' in result:
        return f"Patient not found: {result['error']}"
    patient = result['patient']
    diagnoses = result.get('recent_diagnoses', [])
    prescriptions = result.get('active_prescriptions', [])

    lines = [
        f"Patient: {patient['name']} | Age: {patient['age']} | Gender: {patient['gender']}",
        f"Blood Group: {patient['blood_group']} | Status: {patient['status']}",
        f"Insurance: {patient['insurance_id']}\n",
        "Recent Diagnoses:"
    ]
    for d in diagnoses[:3]:
        lines.append(f"  - {d['condition_name']} ({d['severity']}) on {d['diagnosis_date']}")
    lines.append("\nActive Prescriptions:")
    for p in prescriptions[:5]:
        lines.append(f"  - {p['medication_name']} {p['dosage']} {p['frequency']}")

    return "\n".join(lines)


@tool
def get_active_medications(patient_id: str) -> str:
    """Get all active medications/prescriptions for a patient.
    Use this when asked about a patient's current medications."""
    result = get_prescription_report(patient_id=patient_id)
    if not result.get('active_prescriptions'):
        return f"No active prescriptions found for patient {patient_id}"

    lines = [f"Active Prescriptions for {patient_id}:"]
    for p in result['active_prescriptions']:
        lines.append(
            f"  - {p['medication_name']} {p['dosage']} | {p['frequency']} | "
            f"Prescribed by {p['doctor_name']}"
        )
    return "\n".join(lines)


@tool
def check_patient_alerts(patient_id: str) -> str:
    """Check if a patient has any pending alerts or critical notifications.
    Use this to check for urgent patient care needs."""
    from database.db_manager import query
    alerts = query(
        "SELECT * FROM alerts WHERE patient_id = %s AND status = 'pending' ORDER BY created_at DESC",
        (patient_id,)
    )
    if not alerts:
        return f"No pending alerts for patient {patient_id}"

    lines = [f"Alerts for {patient_id}:"]
    for a in alerts:
        lines.append(f"  [{a['severity'].upper()}] {a['alert_type']}: {a['message']}")
    return "\n".join(lines)
