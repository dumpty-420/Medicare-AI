"""LangChain tools for alert and notification management."""
from langchain.tools import tool
from database.db_manager import query, execute
from config.logger import get_logger

logger = get_logger(__name__)


@tool
def create_patient_alert(patient_id: str, alert_type: str, message: str, severity: str = "medium") -> str:
    """Create a new alert for a patient.
    Use this when a patient needs urgent attention or follow-up.
    Severity options: low, medium, high, critical"""
    try:
        execute(
            """INSERT INTO alerts (patient_id, alert_type, message, severity, status)
               VALUES (%s, %s, %s, %s, 'pending')""",
            (patient_id, alert_type, message, severity.lower())
        )
        return f"✅ Alert created for patient {patient_id}: [{severity.upper()}] {alert_type} - {message}"
    except Exception as e:
        return f"Failed to create alert: {str(e)}"


@tool
def get_critical_alerts() -> str:
    """Get all critical and high severity pending alerts.
    Use this to check for urgent situations requiring immediate action."""
    alerts = query("""
        SELECT a.*, p.name as patient_name
        FROM alerts a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.severity IN ('critical', 'high') AND a.status = 'pending'
        ORDER BY a.created_at DESC LIMIT 20
    """)

    if not alerts:
        return "No critical or high severity alerts pending."

    lines = [f"Critical/High Alerts ({len(alerts)} pending):"]
    for a in alerts:
        lines.append(
            f"  [{a['severity'].upper()}] {a['patient_name']} ({a['patient_id']}) | "
            f"{a['alert_type']}: {a['message']}"
        )
    return "\n".join(lines)


@tool
def resolve_alert(alert_id: int) -> str:
    """Mark an alert as resolved.
    Use this when an alert has been addressed."""
    try:
        execute(
            "UPDATE alerts SET status = 'resolved' WHERE id = %s",
            (alert_id,)
        )
        return f"✅ Alert #{alert_id} marked as resolved."
    except Exception as e:
        return f"Failed to resolve alert: {str(e)}"
