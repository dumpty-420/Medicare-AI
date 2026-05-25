"""FastAPI routes for alert management."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from tools.alert_tools import create_patient_alert, get_critical_alerts, resolve_alert
from langsmith import traceable

alert_router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


class AlertRequest(BaseModel):
    patient_id: str
    alert_type: str
    message: str
    severity: str = "medium"


@alert_router.get("/critical")
@traceable(name="get_critical_alerts_route", tags=["route:alerts"])
def critical_alerts():
    """Get all critical and high severity pending alerts."""
    try:
        return {"alerts": get_critical_alerts.invoke({})}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@alert_router.post("/")
@traceable(name="create_alert_route", tags=["route:alerts"])
def create_alert(request: AlertRequest):
    """Create a new patient alert."""
    try:
        result = create_patient_alert.invoke({
            "patient_id": request.patient_id,
            "alert_type": request.alert_type,
            "message": request.message,
            "severity": request.severity
        })
        return {"message": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@alert_router.put("/{alert_id}/resolve")
@traceable(name="resolve_alert_route", tags=["route:alerts"])
def resolve(alert_id: int):
    """Resolve a pending alert."""
    try:
        result = resolve_alert.invoke({"alert_id": alert_id})
        return {"message": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
