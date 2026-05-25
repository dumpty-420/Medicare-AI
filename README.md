# MediCare AI 🏥

A multi-agent AI system for Healthcare & Patient Management. Built with LangGraph, Google Gemini, PostgreSQL, and LangSmith — following the same architecture pattern as Inventra Financial Agent.

---

## What it does

- **Patient Management** — view patient profiles, demographics, health history
- **Appointment Tracking** — monitor scheduling, completion, and cancellation rates
- **Diagnosis Analysis** — track conditions, severity distribution, disease trends
- **Doctor Availability** — find doctors by department, specialization, and rating
- **Prescription Management** — active medications and prescription history
- **Department Stats** — bed availability, occupancy rates, department capacity
- **AI-Powered Decisions:**
  - Patient risk assessment based on diagnoses and medications
  - Doctor recommendations based on symptoms
  - Hospital capacity analysis and optimization
  - Treatment insights for specific conditions

---

## Multi-Agent Architecture

```
User Query
    ↓
1. CLASSIFY (LLM) — understands intent, extracts patient_id, department, condition
    ↓
2. GATHER (Report Agent) — fetches structured data from PostgreSQL
    ↓
3. DECIDE (Decision Agent + Gemini AI) — generates AI-powered analysis
    ↓
4. RESPOND — formats human-readable response
```

### Agents

| Agent | Role |
|---|---|
| **Coordinator** | LangGraph orchestrator — routes query through the workflow |
| **Report Agent** | Pure data retrieval from PostgreSQL (patients, appointments, diagnoses, etc.) |
| **Decision Agent** | AI analysis using Gemini (risk assessment, doctor recommendation, capacity planning) |

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Google Gemini (`gemini-2.0-flash`) |
| Agent Framework | LangGraph |
| Orchestration | LangChain |
| Database | PostgreSQL |
| Observability | LangSmith |
| API | FastAPI |
| UI | Streamlit |
| Package Manager | uv |

---

## Project Structure

```
medicare-ai/
├── main.py                      # Entry point (web/cli/api/stats/setup)
├── api_main.py                  # FastAPI server
├── pyproject.toml
├── .env.example
├── agents/
│   ├── coordinator.py           # LangGraph workflow orchestrator
│   ├── decision_agent.py        # AI-powered health analysis
│   └── report_agent.py          # Data retrieval functions
├── config/
│   ├── settings.py              # Environment config (Pydantic)
│   └── logger.py                # Logging setup
├── database/
│   ├── schema.sql               # PostgreSQL schema (8 tables)
│   ├── seed_db.py               # Seeds CSV data into DB
│   ├── generate_data.py         # Generates sample CSV data
│   ├── db_manager.py            # DB connection and query helpers
│   ├── memory_manager.py        # Conversation history storage
│   └── data/                    # Sample CSV files
│       ├── departments.csv
│       ├── doctors.csv
│       ├── patients.csv
│       ├── appointments.csv
│       ├── diagnoses.csv
│       └── prescriptions.csv
└── ui/
    └── streamlit_app.py         # Streamlit chat interface
```

---

## Database Schema

| Table | Description |
|---|---|
| `departments` | Hospital departments with bed counts |
| `doctors` | Doctor profiles, specializations, ratings |
| `patients` | Patient demographics and insurance |
| `appointments` | Scheduled and completed appointments |
| `diagnoses` | Patient diagnoses with severity and ICD codes |
| `prescriptions` | Medications prescribed to patients |
| `alerts` | System alerts for critical cases |
| `conversations` | Conversation memory for multi-turn chat |

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/dumpty-420/medicare-ai.git
cd medicare-ai
```

### 2. Install dependencies

```bash
pip install uv
uv sync
```

### 3. Configure environment

```bash
cp .env.example .env
# Add your GEMINI_API_KEY and PostgreSQL credentials
```

### 4. Create PostgreSQL database

In DBeaver or psql:
```sql
CREATE DATABASE medicare_db;
```

### 5. Generate data and seed database

```bash
uv run python main.py setup
```

This runs `generate_data.py` (creates CSVs) then `seed_db.py` (loads into PostgreSQL).

### 6. Run the app

```bash
# Web interface (recommended)
uv run python main.py web

# CLI
uv run python main.py cli

# API server
uv run python main.py api

# Statistics
uv run python main.py stats
```

---

## Sample Queries

```
Show patient statistics
Get info for patient PAT0001
Show high severity diagnoses
Which departments have low bed availability?
Recommend a doctor for chest pain
Analyze hospital capacity
Show all cardiologists
What are active prescriptions for PAT0025?
Treatment insights for hypertension
```

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Health check |
| `/query` | POST | Natural language query |
| `/patients/summary` | GET | Patient overview |
| `/appointments` | GET | Appointment stats |
| `/departments` | GET | Department capacity |
| `/diagnoses` | GET | Diagnosis report |

---

## LangSmith Observability

All agent calls are traced automatically:

| Trace | What it captures |
|---|---|
| `MediCare Assistant` | Full query-to-response flow |
| `classify_node` | Intent classification |
| `gather_node` | Data retrieval |
| `decide_node` | AI decision making |
| `Get Patient Summary` | Patient data fetch |
| `Analyze Patient Risk` | Risk assessment |
| `Recommend Doctor` | Doctor recommendation |

---

## Author

Built by [Seerat Chugh](https://github.com/dumpty-420)
