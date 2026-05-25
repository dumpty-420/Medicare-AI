-- MediCare AI Schema (PostgreSQL)

DROP TABLE IF EXISTS appointments CASCADE;
DROP TABLE IF EXISTS prescriptions CASCADE;
DROP TABLE IF EXISTS diagnoses CASCADE;
DROP TABLE IF EXISTS alerts CASCADE;
DROP TABLE IF EXISTS conversations CASCADE;
DROP TABLE IF EXISTS patients CASCADE;
DROP TABLE IF EXISTS doctors CASCADE;
DROP TABLE IF EXISTS departments CASCADE;

-- Departments
CREATE TABLE departments (
    department_id TEXT PRIMARY KEY,
    name TEXT,
    floor INTEGER,
    head_doctor TEXT,
    total_beds INTEGER,
    available_beds INTEGER
);

-- Doctors
CREATE TABLE doctors (
    doctor_id TEXT PRIMARY KEY,
    name TEXT,
    department_id TEXT REFERENCES departments(department_id),
    specialization TEXT,
    experience_years INTEGER,
    availability TEXT,
    rating NUMERIC(3,1),
    max_patients_per_day INTEGER
);

-- Patients
CREATE TABLE patients (
    patient_id TEXT PRIMARY KEY,
    name TEXT,
    age INTEGER,
    gender TEXT,
    blood_group TEXT,
    contact TEXT,
    address TEXT,
    emergency_contact TEXT,
    insurance_id TEXT,
    registered_date DATE,
    status TEXT DEFAULT 'active'
);

-- Appointments
CREATE TABLE appointments (
    id SERIAL PRIMARY KEY,
    patient_id TEXT REFERENCES patients(patient_id),
    doctor_id TEXT REFERENCES doctors(doctor_id),
    appointment_date DATE,
    appointment_time TEXT,
    status TEXT DEFAULT 'scheduled',
    reason TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Diagnoses
CREATE TABLE diagnoses (
    id SERIAL PRIMARY KEY,
    patient_id TEXT REFERENCES patients(patient_id),
    doctor_id TEXT REFERENCES doctors(doctor_id),
    diagnosis_date DATE,
    condition_name TEXT,
    severity TEXT,
    icd_code TEXT,
    treatment_plan TEXT,
    follow_up_date DATE
);

-- Prescriptions
CREATE TABLE prescriptions (
    id SERIAL PRIMARY KEY,
    patient_id TEXT REFERENCES patients(patient_id),
    doctor_id TEXT REFERENCES doctors(doctor_id),
    diagnosis_id INTEGER REFERENCES diagnoses(id),
    medication_name TEXT,
    dosage TEXT,
    frequency TEXT,
    duration_days INTEGER,
    prescribed_date DATE,
    status TEXT DEFAULT 'active'
);

-- Alerts
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    patient_id TEXT REFERENCES patients(patient_id),
    alert_type TEXT,
    message TEXT,
    severity TEXT DEFAULT 'medium',
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversation history
CREATE TABLE conversations (
    id SERIAL PRIMARY KEY,
    session_id TEXT NOT NULL,
    user_message TEXT,
    assistant_message TEXT,
    intent TEXT,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
