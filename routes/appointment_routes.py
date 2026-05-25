"""FastAPI routes for appointment management."""
from fastapi import APIRouter, HTTPException
from typing import Optional
from agents.report_agent import get_appointment_status
from langsmith import traceable

appointment_router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


@appointment_router.get("/")
@traceable(name="get_appointments", tags=["route:appointments"])
def get_appointments(days: int = 30):
    """Get appointment statistics for the last N days."""
    try:
        return get_appointment_status(days=days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@appointment_router.get("/upcoming")
@traceable(name="get_upcoming", tags=["route:appointments"])
def get_upcoming(days: int = 7):
    """Get upcoming scheduled appointments."""
    try:
        from tools.appointment_tools import get_upcoming_appointments
        return {"appointments": get_upcoming_appointments.invoke({"days": days})}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@appointment_router.get("/no-shows")
@traceable(name="get_no_shows", tags=["route:appointments"])
def get_no_shows():
    """Get list of no-show patients."""
    try:
        from tools.appointment_tools import get_no_show_patients
        return {"no_shows": get_no_show_patients.invoke({})}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
