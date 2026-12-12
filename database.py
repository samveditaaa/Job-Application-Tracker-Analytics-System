import sqlite3
from pathlib import Path
from datetime import date

STATUSES = {"Applied", "Interview", "Rejected", "Selected"}

DB_NAME = Path(__file__).resolve().parent / "job_tracker.db"


def get_connection():
    """Create and return a database connection."""
    return sqlite3.connect(DB_NAME)


def create_table():
    """Create the job applications table."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            job_role TEXT NOT NULL,
            location TEXT,
            application_date TEXT NOT NULL,
            status TEXT NOT NULL,
            salary TEXT,
            interviewed INTEGER NOT NULL DEFAULT 0
        )
    """)

    columns = {row[1] for row in cursor.execute("PRAGMA table_info(job_applications)")}
    if "interviewed" not in columns:
        cursor.execute("ALTER TABLE job_applications ADD COLUMN interviewed INTEGER NOT NULL DEFAULT 0")
        cursor.execute("UPDATE job_applications SET interviewed = 1 WHERE status = 'Interview'")
    connection.commit()
    connection.close()


def add_application(company, job_role, location,
                    application_date, status, salary):

    company, job_role = company.strip(), job_role.strip()
    if not company or not job_role:
        raise ValueError("Company and role are required.")
    if date.fromisoformat(application_date).isoformat() != application_date:
        raise ValueError("Use YYYY-MM-DD for the date.")
    if status not in STATUSES:
        raise ValueError("Invalid status.")
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO job_applications
        (company, job_role, location, application_date, status, salary, interviewed)

        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        company,
        job_role,
        location,
        application_date,
        status,
        salary,
        int(status == "Interview")
    ))

    connection.commit()
    connection.close()


def get_all_applications():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, company, job_role, location, application_date, status, salary
        FROM job_applications
        ORDER BY application_date DESC
    """)

    applications = cursor.fetchall()

    connection.close()

    return applications


def update_status(application_id, new_status):
    if new_status not in STATUSES:
        raise ValueError("Invalid status.")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE job_applications
        SET status = ?, interviewed = CASE WHEN ? = 'Interview' THEN 1 ELSE interviewed END
        WHERE id = ?
    """, (
        new_status,
        new_status,
        application_id
    ))

    changed = cursor.rowcount > 0
    connection.commit()
    connection.close()
    return changed


def delete_application(application_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM job_applications
        WHERE id = ?
    """, (application_id,))

    changed = cursor.rowcount > 0
    connection.commit()
    connection.close()
    return changed
