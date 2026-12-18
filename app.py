import hmac
import os
import re
import sqlite3
from functools import wraps

from flask import ( # pyright: ignore[reportMissingImports]
    Flask, render_template, request, redirect, url_for, flash, session, abort
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clinic.db")

SERVICES = [
    {"icon": "🦷", "name": "Teeth Cleaning", "desc": "Professional scaling and polishing for a fresh, healthy smile."},
    {"icon": "✨", "name": "Teeth Whitening", "desc": "Safe whitening that brightens your smile in one visit."},
    {"icon": "🔧", "name": "Dental Implants", "desc": "Permanent, natural-looking replacement for missing teeth."},
    {"icon": "😁", "name": "Orthodontics", "desc": "Braces and clear aligners to straighten your teeth."},
    {"icon": "👶", "name": "Kids Dentistry", "desc": "Gentle, friendly care for your little ones."},
    {"icon": "🚑", "name": "Emergency Care", "desc": "Fast help for toothache, injuries and broken teeth."},
]

DOCTORS = [
    {"name": "Dr. Sara Ahmed", "role": "Lead Dentist"},
    {"name": "Dr. Omar Hassan", "role": "Orthodontist"},
    {"name": "Dr. Laila Nabil", "role": "Pediatric Dentist"},
]

TESTIMONIALS = [
    {"text": "Painless and professional. Best clinic I have visited.", "who": "Mona K."},
    {"text": "My whitening results are amazing. Highly recommended.", "who": "Karim S."},
    {"text": "My kids actually enjoy going to the dentist now.", "who": "Heba R."},
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                service TEXT NOT NULL,
                date TEXT NOT NULL,
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        conn.commit()
    finally:
        conn.close()


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    return render_template(
        "index.html",
        services=SERVICES,
        doctors=DOCTORS,
        testimonials=TESTIMONIALS,
    )


@app.route("/book", methods=["POST"])
def book():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()
    date = request.form.get("date", "").strip()
    message = request.form.get("message", "").strip()

    valid_services = [s["name"] for s in SERVICES]
    if not name or not phone or not date or service not in valid_services:
        flash("Please fill in all required fields.", "error")
        return redirect(url_for("index") + "#booking")
    if not re.fullmatch(r"[0-9+\-\s]{7,20}", phone):
        flash("Please enter a valid phone number.", "error")
        return redirect(url_for("index") + "#booking")

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO appointments (name, phone, service, date, message) VALUES (?, ?, ?, ?, ?)",
            (name[:100], phone, service, date, message[:500]),
        )
        conn.commit()
    finally:
        conn.close()
    flash("Thank you! Your appointment request was received. We will call you soon.", "success")
    return redirect(url_for("index") + "#booking")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if hmac.compare_digest(password.encode(), ADMIN_PASSWORD.encode()):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Wrong password.", "error")
    return render_template("admin_login.html")


@app.route("/admin")
@admin_required
def admin():
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM appointments ORDER BY date ASC, created_at DESC"
        ).fetchall()
    finally:
        conn.close()
    return render_template("admin.html", appointments=rows)


@app.route("/admin/delete/<int:appointment_id>", methods=["POST"])
@admin_required
def admin_delete(appointment_id):
    conn = get_db()
    try:
        conn.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        conn.commit()
    finally:
        conn.close()
    flash("Appointment deleted.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
