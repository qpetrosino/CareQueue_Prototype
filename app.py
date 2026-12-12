"""CareQueue front-desk web app (Flask).

Run:  python app.py   then open http://127.0.0.1:5000
"""
from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, url_for

import database

app = Flask(__name__)
app.secret_key = "carequeue-demo-only"  # classroom prototype, not a real secret

DEMO_PROVIDERS = ["Dr. Lee", "Dr. Patel", "Dr. Garcia"]


def setup():
    """Create the tables and add demo providers the first time."""
    database.initialize_database()
    if not database.get_providers():
        for name in DEMO_PROVIDERS:
            database.register_provider(name)


# ---------- validation (FR-07) ----------

def valid_date(text):
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def parse_appointment_time(text):
    """Accepts 'YYYY-MM-DDTHH:MM' (browser) or 'YYYY-MM-DD HH:MM'.
    Returns 'YYYY-MM-DD HH:MM' or None if invalid."""
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            pass
    return None


# ---------- pages ----------

@app.route("/")
def index():
    day = request.args.get("date") or date.today().isoformat()
    if not valid_date(day):
        flash("Date must be YYYY-MM-DD.", "error")
        day = date.today().isoformat()

    provider = request.args.get("provider", "")
    status = request.args.get("status", "")

    appointments = database.get_appointments_by_date(day)
    if provider:
        appointments = [a for a in appointments if a[2] == provider]
    if status:
        appointments = [a for a in appointments if a[4] == status]

    return render_template(
        "index.html",
        day=day,
        provider=provider,
        status=status,
        appointments=appointments,
        patients=database.get_patients(),
        providers=database.get_providers(),
    )


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.route("/patients", methods=["POST"])
def add_patient():
    name = request.form.get("name", "").strip()
    dob = request.form.get("dob", "").strip()

    if not name or not dob:
        flash("Patient name and date of birth are required.", "error")
    elif not valid_date(dob):
        flash("Date of birth must be YYYY-MM-DD.", "error")
    else:
        database.register_patient(name, dob)
        flash(f"Patient {name} registered.", "ok")
    return redirect(url_for("index"))


@app.route("/appointments", methods=["POST"])
def add_appointment():
    patient_id = request.form.get("patient_id", "")
    provider_id = request.form.get("provider_id", "")
    when = parse_appointment_time(request.form.get("time", "").strip())

    if not patient_id or not provider_id or not request.form.get("time"):
        flash("Patient, provider and time are all required.", "error")
        return redirect(url_for("index"))
    if when is None:
        flash("Time must be YYYY-MM-DD HH:MM.", "error")
        return redirect(url_for("index"))

    appt_id = database.book_appointment(int(patient_id), int(provider_id), when)
    if appt_id is None:
        flash("That provider is already booked at that time.", "error")
    else:
        flash("Appointment booked.", "ok")
    return redirect(url_for("index", date=when[:10]))


@app.route("/appointments/<int:appt_id>/checkin", methods=["POST"])
def check_in(appt_id):
    if database.check_in_appointment(appt_id):
        flash("Patient checked in.", "ok")
    else:
        flash("Only scheduled appointments can be checked in.", "error")
    return redirect(request.referrer or url_for("index"))


@app.route("/appointments/<int:appt_id>/cancel", methods=["POST"])
def cancel(appt_id):
    if database.cancel_appointment(appt_id):
        flash("Appointment canceled.", "ok")
    else:
        flash("Only scheduled appointments can be canceled.", "error")
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    setup()
    app.run(host="0.0.0.0", port=5000)  # 0.0.0.0 lets other computers on the network connect
