import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import app
import database


class TestApp(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self.temp_dir.name, "test.db")

        def test_connection():
            conn = sqlite3.connect(db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn

        self.patcher = patch.object(database, "get_connection", side_effect=test_connection)
        self.patcher.start()
        app.setup()
        self.client = app.app.test_client()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def book(self, time="2026-12-14T09:00"):
        return self.client.post("/appointments", data={
            "patient_id": "1", "provider_id": "1", "time": time,
        }, follow_redirects=True)

    def test_demo_providers_added(self):
        self.assertEqual(len(database.get_providers()), 3)

    def test_register_patient(self):
        page = self.client.post("/patients", data={"name": "Jane Doe", "dob": "1990-01-01"},
                                follow_redirects=True)
        self.assertIn(b"Patient Jane Doe registered.", page.data)

    def test_register_patient_validation(self):
        page = self.client.post("/patients", data={"name": "", "dob": ""}, follow_redirects=True)
        self.assertIn(b"required", page.data)
        page = self.client.post("/patients", data={"name": "Jane", "dob": "01/01/1990"},
                                follow_redirects=True)
        self.assertIn(b"YYYY-MM-DD", page.data)
        self.assertEqual(database.get_patients(), [])

    def test_book_and_view_schedule(self):
        database.register_patient("Jane Doe", "1990-01-01")
        page = self.book()
        self.assertIn(b"Appointment booked.", page.data)
        self.assertIn(b"Jane Doe", page.data)
        self.assertIn(b"09:00", page.data)

    def test_duplicate_booking_rejected(self):
        database.register_patient("Jane Doe", "1990-01-01")
        self.book()
        page = self.book()
        self.assertIn(b"already booked", page.data)

    def test_bad_time_rejected(self):
        database.register_patient("Jane Doe", "1990-01-01")
        page = self.book(time="tomorrow")
        self.assertIn(b"Time must be", page.data)

    def test_check_in_once_and_cancel(self):
        database.register_patient("Jane Doe", "1990-01-01")
        self.book()
        self.book(time="2026-12-14T10:00")
        page = self.client.post("/appointments/1/checkin", follow_redirects=True)
        self.assertIn(b"Patient checked in.", page.data)
        page = self.client.post("/appointments/1/checkin", follow_redirects=True)
        self.assertIn(b"Only scheduled", page.data)
        page = self.client.post("/appointments/2/cancel", follow_redirects=True)
        self.assertIn(b"Appointment canceled.", page.data)

    def test_help_page(self):
        page = self.client.get("/help")
        self.assertIn(b"How to book an appointment", page.data)

    def test_empty_day(self):
        page = self.client.get("/?date=2026-01-01")
        self.assertIn(b"No appointments for this day.", page.data)


if __name__ == "__main__":
    unittest.main()
