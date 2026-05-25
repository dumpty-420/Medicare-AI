"""Report Agent - Pure data retrieval functions for MediCare AI."""

from typing import Dict, Any, List, Optional
from langsmith import traceable
from database.db_manager import query, to_dataframe
from config.logger import get_logger

logger = get_logger(__name__)


@traceable(name="Get Patient Summary", tags=["data-gathering", "patients"])
def get_patient_summary(patient_id: Optional[str] = None) -> Dict[str, Any]:
    """Get patient statistics and overview."""
    if patient_id:
        sql = "SELECT * FROM patients WHERE patient_id = %s"
        result = query(sql, (patient_id,))
        if not result:
            return {"error": f"Patient {patient_id} not found"}
        patient = result[0]

        diagnoses = query(
            "SELECT * FROM diagnoses WHERE patient_id = %s ORDER BY diagnosis_date DESC LIMIT 5",
            (patient_id,),
        )
        prescriptions = query(
            "SELECT * FROM prescriptions WHERE patient_id = %s AND status = 'active'",
            (patient_id,),
        )
        appointments = query(
            "SELECT a.*, d.name as doctor_name FROM appointments a "
            "JOIN doctors d ON a.doctor_id = d.doctor_id "
            "WHERE a.patient_id = %s ORDER BY appointment_date DESC LIMIT 5",
            (patient_id,),
        )

        return {
            "patient": patient,
            "recent_diagnoses": diagnoses,
            "active_prescriptions": prescriptions,
            "recent_appointments": appointments,
        }

    df = to_dataframe("SELECT * FROM patients")
    return {
        "total_patients": len(df),
        "active_patients": len(df[df["status"] == "active"]),
        "by_gender": df["gender"].value_counts().to_dict(),
        "by_blood_group": df["blood_group"].value_counts().to_dict(),
        "avg_age": round(df["age"].mean(), 1),
    }


@traceable(name="Get Appointment Status", tags=["data-gathering", "appointments"])
def get_appointment_status(days: int = 30) -> Dict[str, Any]:
    """Get appointment statistics."""
    df = to_dataframe(
        "SELECT a.*, p.name as patient_name, d.name as doctor_name "
        "FROM appointments a "
        "JOIN patients p ON a.patient_id = p.patient_id "
        "JOIN doctors d ON a.doctor_id = d.doctor_id"
    )

    return {
        "total_appointments": len(df),
        "by_status": df["status"].value_counts().to_dict() if not df.empty else {},
        "completion_rate": round(
            len(df[df["status"] == "completed"]) / max(len(df), 1) * 100, 1
        ),
        "cancellation_rate": round(
            len(df[df["status"] == "cancelled"]) / max(len(df), 1) * 100, 1
        ),
        "recent_appointments": df.head(10).to_dict("records") if not df.empty else [],
    }


@traceable(name="Get Diagnosis Report", tags=["data-gathering", "diagnoses"])
def get_diagnosis_report(severity: Optional[str] = None) -> Dict[str, Any]:
    """Get diagnosis statistics and trends."""

    # Use query() for all DB calls — avoids SQLAlchemy text() param issues
    all_diagnoses = query("SELECT * FROM diagnoses")

    if not all_diagnoses:
        return {"error": "No diagnoses found"}

    if severity:
        filtered = [d for d in all_diagnoses if d["severity"] == severity.upper()]
    else:
        filtered = all_diagnoses

    from collections import Counter

    conditions = dict(Counter(d["condition_name"] for d in filtered).most_common(10))
    severity_dist = dict(Counter(d["severity"] for d in filtered))

    high_severity = query(
        "SELECT d.*, p.name as patient_name FROM diagnoses d "
        "JOIN patients p ON d.patient_id = p.patient_id "
        "WHERE d.severity = 'HIGH' ORDER BY d.diagnosis_date DESC LIMIT 10"
    )

    return {
        "total_diagnoses": len(filtered),
        "top_conditions": conditions,
        "severity_distribution": severity_dist,
        "high_severity_cases": high_severity,
    }


@traceable(name="Get Doctor Availability", tags=["data-gathering", "doctors"])
def get_doctor_availability(department: Optional[str] = None) -> Dict[str, Any]:
    """Get doctor availability and workload."""
    if department:
        docs = query(
            "SELECT d.*, dept.name as department_name FROM doctors d "
            "JOIN departments dept ON d.department_id = dept.department_id "
            "WHERE dept.name ILIKE %s",
            (f"%{department}%",),
        )
    else:
        docs = query(
            "SELECT d.*, dept.name as department_name FROM doctors d "
            "JOIN departments dept ON d.department_id = dept.department_id "
            "ORDER BY d.rating DESC"
        )

    return {
        "total_doctors": len(docs),
        "doctors": docs,
        "avg_rating": round(sum(d["rating"] for d in docs) / max(len(docs), 1), 2)
        if docs
        else 0,
    }


@traceable(name="Get Prescription Report", tags=["data-gathering", "prescriptions"])
def get_prescription_report(patient_id: Optional[str] = None) -> Dict[str, Any]:
    """Get prescription statistics."""
    if patient_id:
        presc = query(
            "SELECT p.*, d.name as doctor_name FROM prescriptions p "
            "JOIN doctors d ON p.doctor_id = d.doctor_id "
            "WHERE p.patient_id = %s AND p.status = 'active'",
            (patient_id,),
        )
        return {
            "patient_id": patient_id,
            "active_prescriptions": presc,
            "count": len(presc),
        }

    result = query("SELECT * FROM prescriptions")
    df = to_dataframe("SELECT * FROM prescriptions")

    top_meds = (
        df["medication_name"].value_counts().head(10).to_dict() if not df.empty else {}
    )

    return {
        "total_prescriptions": len(result),
        "active": len([r for r in result if r["status"] == "active"]),
        "top_medications": top_meds,
    }


@traceable(name="Get Department Stats", tags=["data-gathering", "departments"])
def get_department_stats() -> Dict[str, Any]:
    """Get hospital department statistics."""
    depts = query("""
        SELECT dept.*, COUNT(d.doctor_id) as doctor_count
        FROM departments dept
        LEFT JOIN doctors d ON dept.department_id = d.department_id
        GROUP BY dept.department_id, dept.name, dept.floor, dept.head_doctor,
                 dept.total_beds, dept.available_beds
        ORDER BY dept.name
    """)

    total_beds = sum(d["total_beds"] for d in depts)
    available_beds = sum(d["available_beds"] for d in depts)

    return {
        "total_departments": len(depts),
        "departments": depts,
        "total_beds": total_beds,
        "available_beds": available_beds,
        "occupancy_rate": round(
            (total_beds - available_beds) / max(total_beds, 1) * 100, 1
        ),
    }
