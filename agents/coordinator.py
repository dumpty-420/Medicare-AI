"""LangGraph Coordinator - Orchestrates the MediCare AI multi-agent workflow."""
import operator
from typing import Dict, Any, TypedDict, Annotated, Sequence, Optional
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langsmith import traceable

from agents.decision_agent import (
    analyze_patient_risk, recommend_doctor,
    analyze_hospital_capacity, generate_treatment_insights
)
from agents.report_agent import (
    get_patient_summary, get_appointment_status,
    get_diagnosis_report, get_doctor_availability,
    get_prescription_report, get_department_stats
)
from database.memory_manager import add_conversation
from config.settings import get_settings
from config.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    query: str
    intent: str
    patient_id: Optional[str]
    department: Optional[str]
    condition: Optional[str]
    severity: Optional[str]
    data_result: Dict[str, Any]
    decision_result: Dict[str, Any]
    final_response: str


# ── Pure helpers ──────────────────────────────────────────────────────────────

def build_classification_prompt(query: str) -> str:
    return f"""Classify this healthcare query and extract parameters.

Query: "{query}"

Intents:
- patient_summary: Get patient info or overview (e.g. "show patient PAT0001" or "patient stats")
- appointment_status: Appointment info and scheduling
- diagnosis_report: Diagnoses, conditions, disease trends
- doctor_availability: Doctor info and availability
- prescription_report: Medication and prescription info
- department_stats: Hospital departments and bed availability
- patient_risk: Analyze a specific patient's health risk (needs patient_id)
- doctor_recommendation: Recommend a doctor based on symptoms
- capacity_analysis: Hospital capacity and operations analysis
- treatment_insights: Treatment info for a condition
- general: General greeting or unclear query

Extract:
- patient_id: If a patient ID like PAT0001 is mentioned, else none
- department: Department name if mentioned, else none
- condition: Medical condition if mentioned, else none
- severity: HIGH/MEDIUM/LOW if mentioned, else none

Format:
intent: <name>
patient_id: <value_or_none>
department: <value_or_none>
condition: <value_or_none>
severity: <value_or_none>"""


def parse_classification(content: str) -> Dict[str, Optional[str]]:
    result = {'intent': 'general', 'patient_id': None, 'department': None, 'condition': None, 'severity': None}
    for line in content.strip().split("\n"):
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key, val = key.strip(), val.strip()
        if val.lower() == "none":
            continue
        if key in result:
            result[key] = val
    return result


# ── Node functions ────────────────────────────────────────────────────────────

def classify_intent(state: AgentState, llm: ChatGoogleGenerativeAI) -> AgentState:
    query = state.get("query", "")
    response = llm.invoke([HumanMessage(content=build_classification_prompt(query))])
    parsed = parse_classification(response.content)
    state.update(parsed)
    logger.info(f"Intent: {parsed['intent']} | patient_id={parsed['patient_id']} | dept={parsed['department']}")
    return state


def gather_data(state: AgentState) -> AgentState:
    intent = state["intent"]
    patient_id = state.get("patient_id")
    department = state.get("department")
    severity = state.get("severity")

    data_gatherers = {
        "patient_summary": lambda: get_patient_summary(patient_id),
        "appointment_status": lambda: get_appointment_status(days=30),
        "diagnosis_report": lambda: get_diagnosis_report(severity),
        "doctor_availability": lambda: get_doctor_availability(department),
        "prescription_report": lambda: get_prescription_report(patient_id),
        "department_stats": lambda: get_department_stats(),
    }

    data_result = data_gatherers.get(intent, lambda: {})()
    state["data_result"] = data_result
    logger.info(f"Data gathered for intent: {intent}")
    return state


def make_decision(state: AgentState) -> AgentState:
    intent = state["intent"]
    patient_id = state.get("patient_id")
    query = state.get("query", "")
    condition = state.get("condition")
    department = state.get("department")

    decision_makers = {
        "patient_risk": lambda: analyze_patient_risk(patient_id or "PAT0001"),
        "doctor_recommendation": lambda: recommend_doctor(query, department),
        "capacity_analysis": lambda: analyze_hospital_capacity(),
        "treatment_insights": lambda: generate_treatment_insights(condition or query),
    }

    decision_result = decision_makers.get(intent, lambda: {})()
    state["decision_result"] = decision_result
    logger.info(f"Decision made for intent: {intent}")
    return state


# ── Formatters ────────────────────────────────────────────────────────────────

def format_patient_summary(data: Dict, patient_id: Optional[str]) -> str:
    if 'error' in data:
        return f"Patient lookup: {data['error']}"
    if patient_id and 'patient' in data:
        p = data['patient']
        lines = [
            f"PATIENT PROFILE: {p['name']}",
            f"ID: {p['patient_id']} | Age: {p['age']} | Gender: {p['gender']}",
            f"Blood Group: {p['blood_group']} | Status: {p['status']}",
            f"Insurance: {p['insurance_id']}\n",
        ]
        if data.get('recent_diagnoses'):
            lines.append("RECENT DIAGNOSES:")
            for d in data['recent_diagnoses'][:3]:
                lines.append(f"  - {d['condition_name']} ({d['severity']}) on {d['diagnosis_date']}")
        if data.get('active_prescriptions'):
            lines.append("\nACTIVE PRESCRIPTIONS:")
            for p in data['active_prescriptions'][:5]:
                lines.append(f"  - {p['medication_name']} {p['dosage']} - {p['frequency']}")
        return "\n".join(lines)

    return (
        f"PATIENT OVERVIEW\n\n"
        f"Total Patients: {data.get('total_patients', 0)}\n"
        f"Active Patients: {data.get('active_patients', 0)}\n"
        f"Average Age: {data.get('avg_age', 0)} years\n"
        f"By Gender: {data.get('by_gender', {})}"
    )


def format_appointments(data: Dict) -> str:
    return (
        f"APPOINTMENT STATUS\n\n"
        f"Total: {data.get('total_appointments', 0)}\n"
        f"Completion Rate: {data.get('completion_rate', 0)}%\n"
        f"Cancellation Rate: {data.get('cancellation_rate', 0)}%\n"
        f"By Status: {data.get('by_status', {})}"
    )


def format_diagnoses(data: Dict) -> str:
    if 'error' in data:
        return f"Diagnosis Report: {data['error']}"
    top = "\n".join([f"  - {k}: {v} cases" for k, v in list(data.get('top_conditions', {}).items())[:5]])
    return (
        f"DIAGNOSIS REPORT\n\n"
        f"Total Diagnoses: {data.get('total_diagnoses', 0)}\n"
        f"Severity: {data.get('severity_distribution', {})}\n\n"
        f"Top Conditions:\n{top}"
    )


def format_doctors(data: Dict) -> str:
    lines = [f"DOCTOR AVAILABILITY\n\nTotal: {data.get('total_doctors', 0)} | Avg Rating: {data.get('avg_rating', 0)}/5\n"]
    for d in data.get('doctors', [])[:8]:
        lines.append(f"  {d['name']} - {d['specialization']} - ⭐{d['rating']} - {d['availability']}")
    return "\n".join(lines)


def format_prescriptions(data: Dict) -> str:
    if 'patient_id' in data:
        presc = data.get('active_prescriptions', [])
        lines = [f"PRESCRIPTIONS FOR {data['patient_id']}\nActive: {data['count']}\n"]
        for p in presc:
            lines.append(f"  - {p['medication_name']} {p['dosage']} ({p['frequency']})")
        return "\n".join(lines)
    top = "\n".join([f"  - {k}: {v} prescriptions" for k, v in list(data.get('top_medications', {}).items())[:5]])
    return f"PRESCRIPTION OVERVIEW\n\nTotal: {data.get('total_prescriptions', 0)}\nActive: {data.get('active', 0)}\n\nTop Medications:\n{top}"


def format_departments(data: Dict) -> str:
    lines = [
        f"DEPARTMENT STATISTICS\n",
        f"Total Departments: {data.get('total_departments', 0)}",
        f"Total Beds: {data.get('total_beds', 0)}",
        f"Available Beds: {data.get('available_beds', 0)}",
        f"Occupancy Rate: {data.get('occupancy_rate', 0)}%\n",
        "DEPARTMENTS:"
    ]
    for d in data.get('departments', []):
        lines.append(f"  {d['name']}: {d['available_beds']}/{d['total_beds']} beds | {d['doctor_count']} doctors")
    return "\n".join(lines)


def format_response(state: AgentState) -> AgentState:
    intent = state["intent"]
    data = state.get("data_result", {})
    decision = state.get("decision_result", {})
    patient_id = state.get("patient_id")

    formatters = {
        "patient_summary": lambda: format_patient_summary(data, patient_id),
        "appointment_status": lambda: format_appointments(data),
        "diagnosis_report": lambda: format_diagnoses(data),
        "doctor_availability": lambda: format_doctors(data),
        "prescription_report": lambda: format_prescriptions(data),
        "department_stats": lambda: format_departments(data),
        "patient_risk": lambda: decision.get('analysis', 'Risk analysis unavailable.'),
        "doctor_recommendation": lambda: decision.get('analysis', 'No recommendations available.'),
        "capacity_analysis": lambda: decision.get('analysis', 'Capacity analysis unavailable.'),
        "treatment_insights": lambda: decision.get('analysis', 'Treatment insights unavailable.'),
    }

    response = formatters.get(intent, lambda: "I'm MediCare AI, your healthcare assistant. How can I help you today?")()
    state["final_response"] = response
    return state


# ── Routing ───────────────────────────────────────────────────────────────────

def route_after_classify(state: AgentState) -> str:
    data_intents = {"patient_summary", "appointment_status", "diagnosis_report",
                    "doctor_availability", "prescription_report", "department_stats"}
    decision_intents = {"patient_risk", "doctor_recommendation", "capacity_analysis", "treatment_insights"}
    intent = state["intent"]
    if intent in data_intents:
        return "gather"
    if intent in decision_intents:
        return "decide"
    return "respond"


def route_after_gather(state: AgentState) -> str:
    return "respond"


# ── Graph ─────────────────────────────────────────────────────────────────────

@traceable(name="Build MediCare Workflow", tags=["workflow:construction"])
def build_workflow(llm: ChatGoogleGenerativeAI):
    workflow = StateGraph(AgentState)

    @traceable(name="classify_node", tags=["node:classify"])
    def classify_node(state):
        return classify_intent(state, llm=llm)

    @traceable(name="gather_node", tags=["node:gather"])
    def gather_node(state):
        return gather_data(state)

    @traceable(name="decide_node", tags=["node:decide"])
    def decide_node(state):
        return make_decision(state)

    @traceable(name="respond_node", tags=["node:respond"])
    def respond_node(state):
        return format_response(state)

    workflow.add_node("classify", classify_node)
    workflow.add_node("gather", gather_node)
    workflow.add_node("decide", decide_node)
    workflow.add_node("respond", respond_node)

    workflow.set_entry_point("classify")
    workflow.add_conditional_edges("classify", route_after_classify,
                                   {"gather": "gather", "decide": "decide", "respond": "respond"})
    workflow.add_conditional_edges("gather", route_after_gather, {"respond": "respond"})
    workflow.add_edge("decide", "respond")
    workflow.add_edge("respond", END)

    return workflow.compile()


@traceable(name="MediCare Assistant", tags=["medicare-v1", "main-flow"])
def process_query(query: str, session_id: Optional[str] = None) -> str:
    """Process a user query through the MediCare multi-agent workflow."""
    settings = get_settings()
    llm = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.2
    )

    workflow = build_workflow(llm)
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "query": query,
        "intent": "",
        "patient_id": None,
        "department": None,
        "condition": None,
        "severity": None,
        "data_result": {},
        "decision_result": {},
        "final_response": ""
    }

    final_state = workflow.invoke(initial_state)
    response = final_state["final_response"]

    try:
        add_conversation(
            session_id=session_id or "default",
            user_message=query,
            assistant_message=response,
            intent=final_state.get('intent'),
            metadata={'patient_id': final_state.get('patient_id')}
        )
    except Exception as e:
        logger.error(f"Failed to save conversation: {e}")

    return response
