"""Generate sample CSV data for MediCare AI."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

random.seed(42)

# Departments
departments = [
    ["DEPT001", "Cardiology", 2, "Dr. Sharma", 30, 12],
    ["DEPT002", "Neurology", 3, "Dr. Patel", 25, 8],
    ["DEPT003", "Orthopedics", 4, "Dr. Kumar", 40, 15],
    ["DEPT004", "Pediatrics", 1, "Dr. Gupta", 35, 20],
    ["DEPT005", "General Medicine", 1, "Dr. Singh", 50, 18],
    ["DEPT006", "Oncology", 5, "Dr. Mehta", 20, 5],
    ["DEPT007", "Dermatology", 2, "Dr. Joshi", 15, 10],
    ["DEPT008", "Psychiatry", 3, "Dr. Verma", 20, 7],
]

with open(DATA_DIR / "departments.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["department_id","name","floor","head_doctor","total_beds","available_beds"])
    w.writerows(departments)

# Doctors
specs = ["Cardiologist","Neurologist","Orthopedic Surgeon","Pediatrician","General Physician","Oncologist","Dermatologist","Psychiatrist"]
avail = ["Mon-Fri", "Mon-Sat", "Tue-Sat", "Mon-Wed-Fri"]
doctor_names = ["Dr. Arjun Sharma","Dr. Priya Patel","Dr. Rahul Kumar","Dr. Sneha Gupta",
                "Dr. Vikram Singh","Dr. Anita Mehta","Dr. Rajesh Joshi","Dr. Kavita Verma",
                "Dr. Suresh Nair","Dr. Deepa Rao","Dr. Manish Shah","Dr. Pooja Iyer",
                "Dr. Anil Reddy","Dr. Sunita Chandra","Dr. Ravi Menon","Dr. Nisha Bose",
                "Dr. Kiran Saxena","Dr. Meera Pillai","Dr. Ashok Trivedi","Dr. Leela Nath"]

doctors = []
for i, name in enumerate(doctor_names):
    dept_idx = i % 8
    doctors.append([
        f"DOC{i+1:03d}", name, f"DEPT{dept_idx+1:03d}",
        specs[dept_idx], random.randint(5, 30),
        random.choice(avail), round(random.uniform(3.5, 5.0), 1),
        random.randint(15, 30)
    ])

with open(DATA_DIR / "doctors.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["doctor_id","name","department_id","specialization","experience_years","availability","rating","max_patients_per_day"])
    w.writerows(doctors)

# Patients
first_names = ["Aarav","Aditi","Anika","Arjun","Bhavya","Chitra","Deepak","Divya","Farhan","Geeta",
               "Harish","Indira","Jayesh","Kavitha","Lakshmi","Manoj","Neha","Om","Priya","Rahul",
               "Rekha","Sachin","Sanjay","Seema","Shiva","Sunita","Tanvi","Umesh","Varsha","Yash"]
last_names = ["Sharma","Patel","Kumar","Gupta","Singh","Mehta","Joshi","Verma","Nair","Rao",
              "Shah","Iyer","Reddy","Chandra","Menon","Bose","Saxena","Pillai","Trivedi","Nath"]
blood_groups = ["A+","A-","B+","B-","O+","O-","AB+","AB-"]
genders = ["Male","Female"]

patients = []
base_date = datetime(2022, 1, 1)
for i in range(100):
    reg_date = base_date + timedelta(days=random.randint(0, 900))
    patients.append([
        f"PAT{i+1:04d}",
        f"{random.choice(first_names)} {random.choice(last_names)}",
        random.randint(5, 85),
        random.choice(genders),
        random.choice(blood_groups),
        f"9{random.randint(100000000, 999999999)}",
        f"{random.randint(1,999)} MG Road, Bengaluru",
        f"9{random.randint(100000000, 999999999)}",
        f"INS{random.randint(10000,99999)}",
        reg_date.strftime("%Y-%m-%d"),
        random.choice(["active","inactive","discharged"])
    ])

with open(DATA_DIR / "patients.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["patient_id","name","age","gender","blood_group","contact","address","emergency_contact","insurance_id","registered_date","status"])
    w.writerows(patients)

# Appointments
statuses = ["scheduled","completed","cancelled","no-show"]
reasons = ["Routine checkup","Follow-up","Chest pain","Fever","Joint pain","Headache","Skin rash","Anxiety","Diabetes management","Hypertension review"]
appts = []
for i in range(500):
    appt_date = base_date + timedelta(days=random.randint(0, 900))
    appts.append([
        f"PAT{random.randint(1,100):04d}",
        f"DOC{random.randint(1,20):03d}",
        appt_date.strftime("%Y-%m-%d"),
        f"{random.randint(9,17):02d}:{random.choice(['00','15','30','45'])}",
        random.choice(statuses),
        random.choice(reasons),
        "Patient consulted successfully" if random.random() > 0.3 else ""
    ])

with open(DATA_DIR / "appointments.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["patient_id","doctor_id","appointment_date","appointment_time","status","reason","notes"])
    w.writerows(appts)

# Diagnoses
conditions = [
    ("Hypertension","HIGH","I10","Lifestyle modification + medication","90 days"),
    ("Type 2 Diabetes","HIGH","E11","Diet control + Metformin","60 days"),
    ("Anxiety Disorder","MEDIUM","F41","CBT + medication","30 days"),
    ("Osteoarthritis","MEDIUM","M15","Physiotherapy + pain management","45 days"),
    ("Migraine","LOW","G43","Triptan therapy","30 days"),
    ("Eczema","LOW","L20","Topical steroids","14 days"),
    ("Common Cold","LOW","J00","Rest + fluids","7 days"),
    ("Asthma","HIGH","J45","Inhaler therapy","ongoing"),
    ("Depression","HIGH","F32","Antidepressants + therapy","90 days"),
    ("Fracture","HIGH","S52","Immobilization + surgery if needed","60 days"),
]

diagnoses = []
for i in range(300):
    cond = random.choice(conditions)
    diag_date = base_date + timedelta(days=random.randint(0, 900))
    follow_up = diag_date + timedelta(days=int(cond[4].split()[0]) if cond[4][0].isdigit() else 30)
    diagnoses.append([
        f"PAT{random.randint(1,100):04d}",
        f"DOC{random.randint(1,20):03d}",
        diag_date.strftime("%Y-%m-%d"),
        cond[0], cond[1], cond[2], cond[3],
        follow_up.strftime("%Y-%m-%d")
    ])

with open(DATA_DIR / "diagnoses.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["patient_id","doctor_id","diagnosis_date","condition_name","severity","icd_code","treatment_plan","follow_up_date"])
    w.writerows(diagnoses)

# Prescriptions
medications = [
    ("Metformin","500mg","Twice daily",90),
    ("Amlodipine","5mg","Once daily",30),
    ("Atorvastatin","10mg","Once daily",90),
    ("Pantoprazole","40mg","Before meals",14),
    ("Paracetamol","500mg","As needed",7),
    ("Cetirizine","10mg","Once daily",14),
    ("Amoxicillin","500mg","Three times daily",7),
    ("Metoprolol","25mg","Twice daily",30),
    ("Sertraline","50mg","Once daily",90),
    ("Ibuprofen","400mg","As needed",5),
]

prescriptions = []
for i in range(400):
    med = random.choice(medications)
    presc_date = base_date + timedelta(days=random.randint(0, 900))
    prescriptions.append([
        f"PAT{random.randint(1,100):04d}",
        f"DOC{random.randint(1,20):03d}",
        random.randint(1,300),
        med[0], med[1], med[2], med[3],
        presc_date.strftime("%Y-%m-%d"),
        random.choice(["active","completed","discontinued"])
    ])

with open(DATA_DIR / "prescriptions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["patient_id","doctor_id","diagnosis_id","medication_name","dosage","frequency","duration_days","prescribed_date","status"])
    w.writerows(prescriptions)

print("✅ All sample data CSVs generated!")
print(f"  departments: {len(departments)}")
print(f"  doctors: {len(doctors)}")
print(f"  patients: {len(patients)}")
print(f"  appointments: {len(appts)}")
print(f"  diagnoses: {len(diagnoses)}")
print(f"  prescriptions: {len(prescriptions)}")
