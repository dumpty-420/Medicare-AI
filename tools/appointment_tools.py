"""LangChain tools for appointment management."""
from langchain.tools import tool
from database.db_manager import query, execute
from config.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)


@tool
def get_upcoming_appointments(days: int = 7) -> str:
    """Get upcoming appointments for the next N days.
    Use this to see scheduled appointments."""
    appointments = query("""
        SELECT a.*, p.name as patient_name, d.name as doctor_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE a.appointment_date BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '%s days'
        AND a.status = 'scheduled'
        ORDER BY a.appointment_date, a.appointment_time
        LIMIT 20
    """, (days,))

    if not appointments:
        return f"No upcoming appointments in the next {days} days."

    lines = [f"Upcoming Appointments (next {days} days):"]
    for a in appointments:
        lines.append(
            f"  {a['appointment_date']} {a['appointment_time']} | "
            f"{a['patient_name']} → Dr. {a['doctor_name']} | {a['reason']}"
        )
    return "\n".join(lines)


@tool
def get_doctor_schedule(doctor_id: str) -> str:
    """Get a doctor's appointment schedule.
    Use this to check a specific doctor's workload."""
    appointments = query("""
        SELECT a.*, p.name as patient_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.doctor_id = %s AND a.status = 'scheduled'
        ORDER BY a.appointment_date DESC LIMIT 10
    """, (doctor_id,))

    doctor = query("SELECT name, specialization FROM doctors WHERE doctor_id = %s", (doctor_id,))
    if not doctor:
        return f"Doctor {doctor_id} not found."

    lines = [f"Schedule for {doctor[0]['name']} ({doctor[0]['specialization']}):"]
    if not appointments:
        lines.append("  No scheduled appointments.")
    for a in appointments:
        lines.append(f"  {a['appointment_date']} {a['appointment_time']} - {a['patient_name']} ({a['reason']})")
    return "\n".join(lines)


@tool
def get_no_show_patients() -> str:
    """Get list of patients who missed their appointments (no-show).
    Use this to identify follow-up needed patients."""
    no_shows = query("""
        SELECT a.*, p.name as patient_name, p.contact
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.status = 'no-show'
        ORDER BY a.appointment_date DESC LIMIT 15
    """)

    if not no_shows:
        return "No no-show records found."

    lines = [f"No-Show Patients ({len(no_shows)} records):"]
    for a in no_shows:
        lines.append(
            f"  {a['patient_name']} | {a['appointment_date']} | "
            f"Contact: {a['contact']} | Reason: {a['reason']}"
        )
    return "\n".join(lines)
