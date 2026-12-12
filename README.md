CareQueue — Clinic Appointment Scheduling & Patient Check-In
CISC 371 | Phase 1: Coding Environment Proof
Project Overview
CareQueue is a classroom prototype for a small outpatient clinic. This initial Python program demonstrates registering a fictional patient, booking a provider appointment, preventing conflicting bookings, and checking a patient in.

The project now includes a simple Flask web page for the front desk (see "Web App" at the bottom). It is a classroom prototype, not a production application.
Requirements
- Python 3
- SQLite (included through Python's built-in sqlite3 module)
- No third-party packages or installation steps required
Files
- prototype.py — Creates an in-memory SQLite database and demonstrates the appointment workflow.
- test_prototype.py — Three automated unit tests using Python's built-in unittest framework.
How to Run
1. Save prototype.py and test_prototype.py in the same folder.
2. Open a terminal or command prompt in that folder.
3. Run the prototype:
   python prototype.py
4. Run the automated tests:
   python -m unittest -v test_prototype.py
On systems where the python command is unavailable, use python3 instead.
Features Demonstrated
- Patient registration: Adds a fictional patient to the database.
- Appointment booking: Assigns a patient, provider, and appointment time.
- Duplicate booking protection: Rejects a second booking for the same provider and time slot.
- Appointment viewing: Displays stored appointment records in the terminal.
- Patient check-in: Changes a scheduled appointment to checked_in.
- Repeat check-in protection: Rejects checking in the same appointment twice.
Automated Tests
The test file contains three tests:
1. test_patient_registration — Checks that a patient is saved correctly.
2. test_booking_and_duplicate_prevention — Checks that conflicting bookings are rejected.
3. test_check_in_once — Checks successful check-in and rejection of repeated check-in.
A successful test run ends with Ran 3 tests and OK.
Current Limitations
- Uses an in-memory SQLite database; data is erased when the program ends.
- Does not yet include a graphical or browser-based interface.
- Does not yet implement appointment cancellation, appointment searches by date, or staff login.
- Provider names are stored directly in appointments rather than in a separate provider table.
Planned Development
Future work includes a front-desk interface, a persistent database, fuller appointment management, field validation, and additional automated tests.
Privacy Note
All patient details used in this prototype are fictional. Do not enter real patient information. This is a class project, not a production clinical system.
## Database (database.py)

For the database part of this project, we used Python and SQLite
to store patient, provider, and appointment information. The
information is saved in a file called carequeue.db so that it
is not lost when the program closes.

### Database Tables

The database has three tables:

- patients: Stores the patient's ID, name, and date of birth.
- providers: Stores the provider's ID and name.
- appointments: Stores appointment information, including
  the patient, provider, date, time, and status.

### Database Functions

- initialize_database(): Creates the tables and database rules.
- register_patient(name, dob): Adds a new patient.
- register_provider(name): Adds a new provider.
- book_appointment(patient_id, provider_id, appointment_time):
  Schedules an appointment and returns its ID. Returns None
  if a database rule is violated.
- get_appointments(): Displays all appointment records.
- get_appointments_by_date(date): Finds appointments by date.
- get_appointments_by_provider(provider_id): Finds appointments
  for a specific provider.
- get_appointments_by_status(status): Finds appointments
  based on their status.
- check_in_appointment(appointment_id): Checks in a patient
  for their scheduled appointment.
- cancel_appointment(appointment_id): Cancels a scheduled
  appointment.

### Database Rules

- A provider cannot have two appointments at the same time.
- A patient cannot check in twice for the same appointment.
- A canceled appointment cannot be checked in.
- A canceled time slot can be booked again.
- Appointments must be connected to an existing patient
  and provider.
- Appointment statuses can only be scheduled, checked_in,
  or canceled.

### Date and Time Formats

- Date of birth: YYYY-MM-DD
- Appointment time: YYYY-MM-DD HH:MM
- Date filter: YYYY-MM-DD

### Running the Database

To create the database, run:

    python database.py

### Testing

We created nine automated tests in test_database.py to make
sure the database functions work correctly.

To run the database tests:

    python -m unittest -v test_database.py

To run all project tests:

    python -m unittest -v

The tests use a temporary database so they do not change
any information stored in carequeue.db.

All nine database tests and the three original prototype
tests passed, for a total of 12 successful tests.

### Next Steps

The database is currently separate from the original prototype.
The next step is to connect the database functions to the
backend so they can be used by the rest of the application.

## Web App (app.py)

A simple one-page front-desk interface built with Flask. It uses the
functions in database.py and saves data to carequeue.db.

### How to run

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in a browser.

Other computers on the same network can open http://SERVER-IP:5000,
where SERVER-IP is the address of the computer running the app.
Allow port 5000 through that computer's firewall if they cannot connect.

### Live demo on Render

The live demo runs as a free Render web service:

- Build command: pip install -r requirements.txt
- Start command: gunicorn wsgi:app

wsgi.py creates the tables and demo providers when the server starts.
On Render's free plan the SQLite file is temporary: data resets when
the service sleeps after 15 idle minutes or is redeployed.

### What the page does

- Register a patient (name and date of birth)
- Book an appointment (patient, provider, date and time)
- View the schedule for a chosen date, filtered by provider or status
- Check in or cancel a scheduled appointment
- A Help page (link at the top) explains each task and error message

Three demo providers (Dr. Lee, Dr. Patel, Dr. Garcia) are added the
first time the app runs.

### Validation

- Missing fields and badly formatted dates or times show an error
  message on the page instead of crashing.
- Booking a provider who is already booked at that time shows an error.
- Only scheduled appointments can be checked in or canceled.

### Tests

test_app.py has nine tests for the web pages. To run every test:

    python -m unittest -v

All 21 tests pass (3 prototype, 9 database, 9 web app).

### Not included

Staff login (FR-09) was optional and is not part of this prototype.

