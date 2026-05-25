"""Database seeder script - loads CSV data into PostgreSQL."""
import sys
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

sys.path.append(str(Path(__file__).parent.parent))

from database.db_manager import execute_script, get_engine

DATA_DIR = Path(__file__).parent / "data"
CHUNK_SIZE = 1000

TABLES_NEEDING_ID = ['appointments', 'diagnoses', 'prescriptions', 'alerts', 'conversations']


def load_csv_to_db(table_name: str, csv_file: str, engine, chunk: bool = False) -> int:
    """Load CSV file into database table."""
    print(f"Loading {table_name}...")
    df = pd.read_csv(DATA_DIR / csv_file)

    if table_name in TABLES_NEEDING_ID and 'id' not in df.columns:
        df.insert(0, 'id', range(1, len(df) + 1))

    if chunk:
        for i in range(0, len(df), CHUNK_SIZE):
            df.iloc[i:i+CHUNK_SIZE].to_sql(table_name, engine, if_exists='append', index=False)
    else:
        df.to_sql(table_name, engine, if_exists='append', index=False)

    print(f"✓ Loaded {len(df)} {table_name}")
    return len(df)


def seed_database():
    """Initialize schema and load all CSV data."""
    print("=" * 60)
    print("Starting MediCare AI database seeding (PostgreSQL)...")
    print("=" * 60)

    try:
        execute_script(Path(__file__).parent / "schema.sql")
        print("✓ Schema initialized")

        engine = get_engine()

        print("Truncating existing tables...")
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("""
                TRUNCATE TABLE conversations, alerts, prescriptions, 
                diagnoses, appointments, patients, doctors, departments CASCADE
            """))
            conn.commit()

        counts = {
            'departments': load_csv_to_db('departments', 'departments.csv', engine),
            'doctors': load_csv_to_db('doctors', 'doctors.csv', engine),
            'patients': load_csv_to_db('patients', 'patients.csv', engine),
            'appointments': load_csv_to_db('appointments', 'appointments.csv', engine, chunk=True),
            'diagnoses': load_csv_to_db('diagnoses', 'diagnoses.csv', engine, chunk=True),
            'prescriptions': load_csv_to_db('prescriptions', 'prescriptions.csv', engine, chunk=True),
        }

        print("\n" + "=" * 60)
        print("✓ Seeding completed successfully!")
        for table, count in counts.items():
            print(f"  {table}: {count} records")
        print("=" * 60)
        return True

    except Exception as e:
        print(f"\n{'=' * 60}")
        print(f"✗ Seeding failed: {e}")
        print("=" * 60)
        return False


if __name__ == "__main__":
    sys.exit(0 if seed_database() else 1)
