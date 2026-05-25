"""Main entry point for MediCare AI."""
import os
import argparse
import sys
import subprocess

from dotenv import load_dotenv
load_dotenv()

os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGCHAIN_PROJECT", "MediCare-AI")

from agents.coordinator import process_query
from agents.report_agent import get_patient_summary, get_appointment_status, get_department_stats
from config.logger import get_logger

logger = get_logger(__name__)


def run_cli():
    """Run interactive CLI mode."""
    print("=" * 70)
    print("  MEDICARE AI - Healthcare & Patient Management System")
    print("=" * 70)
    print("\nWelcome! Type your query or 'quit' to exit.\n")
    print("Example queries:")
    print("  - Show patient statistics")
    print("  - Get info for patient PAT0001")
    print("  - Show high severity diagnoses")
    print("  - Recommend a doctor for chest pain")
    print("  - Analyze hospital capacity\n")

    while True:
        try:
            query = input("You: ").strip()
            if not query:
                continue
            if query.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using MediCare AI. Goodbye!")
                break
            response = process_query(query)
            print(f"\nMediCare AI: {response}\n")
        except KeyboardInterrupt:
            print("\n\nThank you for using MediCare AI. Goodbye!")
            break
        except Exception as e:
            logger.error(f"CLI error: {e}")
            print(f"\nError: {str(e)}\n")


def run_web():
    """Run Streamlit web interface."""
    print("Starting MediCare AI web interface...")
    print("The app will open in your browser at http://localhost:8501")
    print("Press Ctrl+C to stop.\n")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "ui/streamlit_app.py",
        "--server.headless", "false"
    ])


def run_api():
    """Run FastAPI server."""
    print("Starting MediCare AI API server...")
    print("API docs available at http://localhost:8000/docs")
    print("Press Ctrl+C to stop.\n")
    import uvicorn
    uvicorn.run("api_main:app", host="0.0.0.0", port=8000, reload=True)


def show_stats():
    """Show system statistics."""
    print("=" * 70)
    print("  MEDICARE AI SYSTEM STATISTICS")
    print("=" * 70)

    try:
        patients = get_patient_summary()
        print(f"\nPATIENTS:")
        print(f"  Total: {patients.get('total_patients', 0)}")
        print(f"  Active: {patients.get('active_patients', 0)}")
        print(f"  Avg Age: {patients.get('avg_age', 0)} years")

        appts = get_appointment_status(days=30)
        print(f"\nAPPOINTMENTS (Last 30 days):")
        print(f"  Total: {appts.get('total_appointments', 0)}")
        print(f"  Completion Rate: {appts.get('completion_rate', 0)}%")

        depts = get_department_stats()
        print(f"\nHOSPITAL CAPACITY:")
        print(f"  Total Beds: {depts.get('total_beds', 0)}")
        print(f"  Available: {depts.get('available_beds', 0)}")
        print(f"  Occupancy: {depts.get('occupancy_rate', 0)}%")
    except Exception as e:
        print(f"Error fetching stats: {e}")
        print("Make sure the database is seeded and running.")


def setup_database():
    """Initialize and seed the database."""
    print("Setting up MediCare AI database...")
    print("Step 1: Generating sample data...")
    import subprocess
    subprocess.run([sys.executable, "database/generate_data.py"])
    print("Step 2: Seeding database...")
    subprocess.run([sys.executable, "database/seed_db.py"])
    print("✅ Database setup complete!")


def main():
    parser = argparse.ArgumentParser(
        description="MediCare AI - Healthcare & Patient Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py web       # Launch web interface
  python main.py cli       # Run interactive CLI
  python main.py api       # Start FastAPI server
  python main.py stats     # Show system statistics
  python main.py setup     # Initialize database
        """
    )
    parser.add_argument('mode', choices=['web', 'cli', 'api', 'stats', 'setup'])
    args = parser.parse_args()

    try:
        if args.mode == 'web':
            run_web()
        elif args.mode == 'cli':
            run_cli()
        elif args.mode == 'api':
            run_api()
        elif args.mode == 'stats':
            show_stats()
        elif args.mode == 'setup':
            setup_database()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\nFatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
