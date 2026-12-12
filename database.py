import os
import sqlite3

# Keep the database file next to this code, whatever folder the app starts from.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "carequeue.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_patients_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def create_providers_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS providers (
            provider_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def create_appointments_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            provider_id INTEGER NOT NULL,
            appointment_time TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
            FOREIGN KEY (provider_id) REFERENCES providers(provider_id)
        )
    """)

    conn.commit()
    conn.close()


def create_constraints():
    conn = get_connection()

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_booking
        ON appointments (provider_id, appointment_time)
        WHERE status != 'canceled'
    """)

    conn.execute("""
        CREATE TRIGGER IF NOT EXISTS valid_status_insert
        BEFORE INSERT ON appointments
        WHEN NEW.status NOT IN ('scheduled', 'checked_in', 'canceled')
        BEGIN
            SELECT RAISE(ABORT, 'Invalid appointment status');
        END
    """)

    conn.execute("""
        CREATE TRIGGER IF NOT EXISTS valid_status_update
        BEFORE UPDATE ON appointments
        WHEN NEW.status NOT IN ('scheduled', 'checked_in', 'canceled')
        BEGIN
            SELECT RAISE(ABORT, 'Invalid appointment status');
        END
    """)

    conn.commit()
    conn.close()

def register_patient(name, dob):
    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO patients (name, dob)
        VALUES (?, ?)
    """, (name, dob))

    patient_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return patient_id

def register_provider(name):
    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO providers (name)
        VALUES (?)
    """, (name,))

    provider_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return provider_id

def book_appointment(patient_id, provider_id, appointment_time):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO appointments
            (patient_id, provider_id, appointment_time)
            VALUES (?, ?, ?)
        """, (patient_id, provider_id, appointment_time))

        appointment_id = cursor.lastrowid
        conn.commit()
        return appointment_id

    except sqlite3.IntegrityError:
        conn.rollback()
        return None

    finally:
        conn.close()


def get_appointments():
    conn = get_connection()

    appointments = conn.execute("""
        SELECT appointments.appointment_id,
               patients.name,
               providers.name,
               appointments.appointment_time,
               appointments.status
        FROM appointments
        JOIN patients
            ON appointments.patient_id = patients.patient_id
        JOIN providers
            ON appointments.provider_id = providers.provider_id
        ORDER BY appointments.appointment_time
    """).fetchall()

    conn.close()

    return appointments

def get_appointments_by_date(date):
    conn = get_connection()

    appointments = conn.execute("""
        SELECT appointments.appointment_id,
               patients.name,
               providers.name,
               appointments.appointment_time,
               appointments.status
        FROM appointments
        JOIN patients
            ON appointments.patient_id = patients.patient_id
        JOIN providers
            ON appointments.provider_id = providers.provider_id
        WHERE DATE(appointments.appointment_time) = ?
        ORDER BY appointments.appointment_time
    """, (date,)).fetchall()

    conn.close()

    return appointments

def get_appointments_by_provider(provider_id):
    conn = get_connection()

    appointments = conn.execute("""
        SELECT appointments.appointment_id,
               patients.name,
               providers.name,
               appointments.appointment_time,
               appointments.status
        FROM appointments
        JOIN patients
            ON appointments.patient_id = patients.patient_id
        JOIN providers
            ON appointments.provider_id = providers.provider_id
        WHERE appointments.provider_id = ?
        ORDER BY appointments.appointment_time
    """, (provider_id,)).fetchall()

    conn.close()

    return appointments

def get_appointments_by_status(status):
    conn = get_connection()

    appointments = conn.execute("""
        SELECT appointments.appointment_id,
               patients.name,
               providers.name,
               appointments.appointment_time,
               appointments.status
        FROM appointments
        JOIN patients
            ON appointments.patient_id = patients.patient_id
        JOIN providers
            ON appointments.provider_id = providers.provider_id
        WHERE appointments.status = ?
        ORDER BY appointments.appointment_time
    """, (status,)).fetchall()

    conn.close()

    return appointments

def check_in_appointment(appointment_id):
    conn = get_connection()

    cursor = conn.execute("""
        UPDATE appointments
        SET status = 'checked_in'
        WHERE appointment_id = ?
        AND status = 'scheduled'
    """, (appointment_id,))

    updated = cursor.rowcount

    conn.commit()
    conn.close()

    return updated > 0

def cancel_appointment(appointment_id):
    conn = get_connection()

    cursor = conn.execute("""
        UPDATE appointments
        SET status = 'canceled'
        WHERE appointment_id = ?
        AND status = 'scheduled'
    """, (appointment_id,))

    updated = cursor.rowcount

    conn.commit()
    conn.close()

    return updated > 0

def get_patients():
    conn = get_connection()
    patients = conn.execute(
        "SELECT patient_id, name, dob FROM patients ORDER BY name"
    ).fetchall()
    conn.close()
    return patients


def get_providers():
    conn = get_connection()
    providers = conn.execute(
        "SELECT provider_id, name FROM providers ORDER BY name"
    ).fetchall()
    conn.close()
    return providers


def initialize_database():
    create_patients_table()
    create_providers_table()
    create_appointments_table()
    create_constraints()


if __name__ == "__main__":
    initialize_database()
    print("CareQueue database initialized successfully.")