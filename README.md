# CareQueue

Clinic appointment scheduling and patient check-in prototype for CISC 371.
Front-desk staff can register patients, book appointments with providers,
view the daily schedule, and check in or cancel appointments.

## Requirements

- Python 3
- Flask (install with `pip install -r requirements.txt`)
- SQLite (built into Python, no setup needed)

On systems where `python` is unavailable, use `python3` instead.

## Run the app

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in a browser. Three demo providers
(Dr. Lee, Dr. Patel, Dr. Garcia) are added the first time the app runs.

## Features

- Register a patient (name and date of birth)
- Book an appointment with a provider for a date and time
- View the schedule for a date, filtered by provider or status
- Check in or cancel a scheduled appointment
- Prevents double-booking a provider and repeat check-ins
- Shows an error message for missing or badly formatted input

## Run the tests

    python -m unittest -v

All 20 tests should pass (3 prototype, 9 database, 8 web app). The tests
use a temporary database and do not change `carequeue.db`.

## Files

- `app.py` — Flask front-desk web page
- `templates/` — HTML template for the web page
- `database.py` — SQLite database functions (data is saved to `carequeue.db`)
- `prototype.py` — original Phase 1 command-line prototype
- `test_app.py`, `test_database.py`, `test_prototype.py` — automated tests
- `requirements.txt` — Python packages needed to run the app

## Notes

- Staff login (FR-09) was optional and is not included.
- All patient data is fictional. Do not enter real patient information.
  This is a class project, not a production clinical system.
