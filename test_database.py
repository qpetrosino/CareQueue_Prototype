import unittest
import tempfile
import os
import sqlite3
from unittest.mock import patch
import database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(
            self.temp_dir.name, "test.db"
        )

        def test_connection():
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn

        self.patcher = patch.object(
            database,
            "get_connection",
            side_effect=test_connection
        )
        self.patcher.start()

        database.initialize_database()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_patient_registration(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )

        conn = database.get_connection()
        patient = conn.execute(
            "SELECT name, dob FROM patients WHERE patient_id = ?",
            (patient_id,)
        ).fetchone()
        conn.close()

        self.assertEqual(patient, ("John Smith", "1995-04-12"))

    def test_provider_registration(self):
        provider_id = database.register_provider("Dr. Lee")

        conn = database.get_connection()
        provider = conn.execute(
            "SELECT name FROM providers WHERE provider_id = ?",
            (provider_id,)
        ).fetchone()
        conn.close()

        self.assertEqual(provider, ("Dr. Lee",))

    def test_appointment_booking(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        appointment_id = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        self.assertIsNotNone(appointment_id)

        appointments = database.get_appointments()

        self.assertEqual(appointments[0], (
            appointment_id,
            "John Smith",
            "Dr. Lee",
            "2026-12-10 09:00",
            "scheduled"
        ))

    def test_duplicate_booking_prevention(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        first_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        second_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        self.assertIsNotNone(first_booking)
        self.assertIsNone(second_booking)
        self.assertEqual(len(database.get_appointments()), 1)

    def test_filter_by_date(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        first_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        database.book_appointment(
            patient_id, provider_id, "2026-12-11 10:00"
        )

        appointments = database.get_appointments_by_date(
            "2026-12-10"
        )

        self.assertEqual(len(appointments), 1)
        self.assertEqual(appointments[0][0], first_booking)

    def test_filter_by_provider(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )

        provider_one = database.register_provider("Dr. Lee")
        provider_two = database.register_provider("Dr. Brown")

        first_booking = database.book_appointment(
            patient_id, provider_one, "2026-12-10 09:00"
        )

        database.book_appointment(
            patient_id, provider_two, "2026-12-10 10:00"
        )

        appointments = database.get_appointments_by_provider(
            provider_one
        )

        self.assertEqual(len(appointments), 1)
        self.assertEqual(appointments[0][0], first_booking)
        self.assertEqual(appointments[0][2], "Dr. Lee")

    def test_filter_by_status(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        first_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        second_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 10:00"
        )

        database.check_in_appointment(first_booking)

        scheduled = database.get_appointments_by_status(
            "scheduled"
        )

        checked_in = database.get_appointments_by_status(
            "checked_in"
        )

        self.assertEqual(len(scheduled), 1)
        self.assertEqual(len(checked_in), 1)
        self.assertEqual(scheduled[0][0], second_booking)
        self.assertEqual(checked_in[0][0], first_booking)

    def test_appointment_check_in(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        appointment_id = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        self.assertTrue(
            database.check_in_appointment(appointment_id)
        )

        self.assertFalse(
            database.check_in_appointment(appointment_id)
        )

        appointments = database.get_appointments()

        self.assertEqual(appointments[0][4], "checked_in")

    def test_appointment_cancellation(self):
        patient_id = database.register_patient(
            "John Smith", "1995-04-12"
        )
        provider_id = database.register_provider("Dr. Lee")

        appointment_id = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        self.assertTrue(
            database.cancel_appointment(appointment_id)
        )

        self.assertFalse(
            database.cancel_appointment(appointment_id)
        )

        self.assertFalse(
            database.check_in_appointment(appointment_id)
        )

        appointments = database.get_appointments()

        self.assertEqual(appointments[0][4], "canceled")

        new_booking = database.book_appointment(
            patient_id, provider_id, "2026-12-10 09:00"
        )

        self.assertIsNotNone(new_booking)


if __name__ == "__main__":
    unittest.main()
