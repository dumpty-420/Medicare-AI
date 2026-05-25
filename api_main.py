"""FastAPI server for MediCare AI."""
import os
from dotenv import load_dotenv
load_dotenv()

os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGCHAIN_PROJECT", "MediCare-AI")

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from agents.coordinator import process_query
from routes.patient_routes import patient_router
from routes.doctor_routes import doctor_router
from routes.appointment_routes import appointment_router
from routes.alert_routes import alert_router

app = FastAPI(
    title="MediCare AI API",
    description="Healthcare & Patient Management Multi-Agent System",
    version="1.0.0"
)

# Register all routers
app.include_router(patient_router)
app.include_router(doctor_router)
app.include_router(appointment_router)
app.include_router(alert_router)


class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class QueryResponse(BaseModel):
    query: str
    response: str
    status: str = "success"


@app.get("/")
def root():
    return {"message": "MediCare AI API is running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "MediCare AI"}


@app.post("/query", response_model=QueryResponse)
def query_endpoint(request: QueryRequest):
    """Natural language query endpoint."""
    try:
        response = process_query(request.query, request.session_id)
        return QueryResponse(query=request.query, response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
