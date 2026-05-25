"""FastAPI routes for doctor management."""
from fastapi import APIRouter, HTTPException
from typing import Optional
from pydantic import BaseModel
from agents.report_agent import get_doctor_availability
from agents.decision_agent import recommend_doctor
from langsmith import traceable

doctor_router = APIRouter(prefix="/api/doctors", tags=["Doctors"])


class RecommendRequest(BaseModel):
    symptoms: str
    department: Optional[str] = None


@doctor_router.get("/")
@traceable(name="get_all_doctors", tags=["route:doctors"])
def get_all_doctors(department: Optional[str] = None):
    """Get all doctors, optionally filtered by department."""
    try:
        return get_doctor_availability(department=department)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@doctor_router.post("/recommend")
@traceable(name="recommend_doctor_route", tags=["route:doctors", "ai"])
def doctor_recommendation(request: RecommendRequest):
    """Get AI-powered doctor recommendation based on symptoms."""
    try:
        return recommend_doctor(symptoms=request.symptoms, department=request.department)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
