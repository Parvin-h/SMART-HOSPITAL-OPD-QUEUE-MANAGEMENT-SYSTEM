from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

DB_PATH = os.environ.get("DB_PATH", "/app/hospital.db")

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_db():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Waiting'
        )
    """)
    connection.commit()
    connection.close()

initialize_db()

@app.route("/")
def home():
    connection = get_db()
    patients = connection.execute(
        "SELECT * FROM patients ORDER BY id"
    ).fetchall()
    current = connection.execute(
        "SELECT id FROM patients WHERE status = 'Serving' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    connection.close()

    return render_template(
        "index.html",
        patients=patients,
        current=current["id"] if current else None
    )

@app.route("/book", methods=["POST"])
def book():
    name = request.form.get("name", "").strip()
    department = request.form.get("department", "").strip()

    allowed_departments = [
        "General Medicine", "Dental", "Orthopedics", "Cardiology"
    ]

    if not name or department not in allowed_departments:
        return "Please enter a valid name and department.", 400

    connection = get_db()
    cursor = connection.execute(
        "INSERT INTO patients (name, department) VALUES (?, ?)",
        (name, department)
    )
    token = cursor.lastrowid
    connection.commit()
    connection.close()

    return redirect(url_for("home", token=token))

@app.route("/next", methods=["POST"])
def next_patient():
    connection = get_db()

    connection.execute(
        "UPDATE patients SET status = 'Completed' WHERE status = 'Serving'"
    )

    patient = connection.execute(
        "SELECT id FROM patients WHERE status = 'Waiting' ORDER BY id LIMIT 1"
    ).fetchone()

    if patient:
        connection.execute(
            "UPDATE patients SET status = 'Serving' WHERE id = ?",
            (patient["id"],)
        )

    connection.commit()
    connection.close()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)