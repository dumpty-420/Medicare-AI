"""FastAPI routes for patient management."""
from fastapi import APIRouter, HTTPException
from typing import Optional
from agents.report_agent import get_patient_summary, get_prescription_report
from agents.decision_agent import analyze_patient_risk
from langsmith import traceable

patient_router = APIRouter(prefix="/api/patients", tags=["Patients"])


@patient_router.get("/")
@traceable(name="get_all_patients", tags=["route:patients"])
def get_all_patients():
    """Get overall patient statistics."""
    try:
        return get_patient_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@patient_router.get("/{patient_id}")
@traceable(name="get_patient_detail", tags=["route:patients"])
def get_patient(patient_id: str):
    """Get detailed info for a specific patient."""
    try:
        result = get_patient_summary(patient_id=patient_id)
        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@patient_router.get("/{patient_id}/risk")
@traceable(name="patient_risk_assessment", tags=["route:patients", "ai"])
def patient_risk(patient_id: str):
    """AI-powered risk assessment for a patient."""
    try:
        return analyze_patient_risk(patient_id=patient_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@patient_router.get("/{patient_id}/prescriptions")
@traceable(name="get_patient_prescriptions", tags=["route:patients"])
def patient_prescriptions(patient_id: str):
    """Get active prescriptions for a patient."""
    try:
        return get_prescription_report(patient_id=patient_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
