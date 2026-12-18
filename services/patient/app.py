import re

import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

from config import DB_CONFIG, PORT, SERVICE_URLS

app = Flask(__name__)


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(HTTPException)
def http_error(exc):
    return error("NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", exc.description, exc.code)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Patient service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def profile(row):
    return {key: row[key] for key in ("patient_id", "name", "email", "phone", "insurance_plan_code", "completed_visits")}


@app.get("/health")
def health():
    return jsonify({"service": "patient", "status": "UP"})


@app.post("/api/patients/register")
def register():
    data = body()
    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")
    plan = data.get("insurance_plan_code") or None
    if not isinstance(name, str) or not name.strip():
        return error("VALIDATION_ERROR", "Name is required", 400)
    if not isinstance(email, str) or "@" not in email or not email.strip():
        return error("VALIDATION_ERROR", "A valid email is required", 400)
    if not isinstance(phone, str) or re.fullmatch(r"01\d{9}", phone) is None:
        return error("VALIDATION_ERROR", "Phone must be 11 digits starting with 01", 400)
    if not isinstance(password, str) or len(password) < 6:
        return error("VALIDATION_ERROR", "Password must contain at least 6 characters", 400)
    if plan is not None:
        if not isinstance(plan, str) or not plan.strip():
            return error("VALIDATION_ERROR", "Insurance plan is invalid", 400)
        try:
            response = requests.get(f"{SERVICE_URLS['billing']}/api/billing/plans/{plan}", timeout=20)
        except requests.RequestException:
            return error("SERVICE_UNAVAILABLE", "Billing service is temporarily unavailable", 503)
        if response.status_code == 404:
            return error("VALIDATION_ERROR", f"Insurance plan {plan} does not exist", 400)
        if response.status_code != 200:
            return error("SERVICE_UNAVAILABLE", "Billing service is temporarily unavailable", 503)
    try:
        with mysql.connector.connect(**DB_CONFIG) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("INSERT INTO patients (name, email, phone, password_hash, insurance_plan_code, completed_visits) VALUES (%s, %s, %s, %s, %s, %s)", (name.strip(), email.strip(), phone, generate_password_hash(password), plan, 0))
            patient_id = cursor.lastrowid
            conn.commit()
            cursor.execute("SELECT patient_id, name, email, phone, insurance_plan_code, completed_visits FROM patients WHERE patient_id=%s", (patient_id,))
            patient = cursor.fetchone()
            cursor.close()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == 1062:
            return error("EMAIL_EXISTS", "This email is already registered", 409)
        raise
    return jsonify(profile(patient)), 201


@app.post("/api/patients/login")
def login():
    data = body()
    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
        return error("VALIDATION_ERROR", "Email and password are required", 400)
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT patient_id, name, password_hash FROM patients WHERE email=%s", (email.strip(),))
        patient = cursor.fetchone()
        cursor.close()
    if patient is None or not check_password_hash(patient["password_hash"], password):
        return error("INVALID_CREDENTIALS", "Incorrect email or password", 401)
    return jsonify({"patient_id": patient["patient_id"], "name": patient["name"]})


@app.get("/api/patients/<int:patient_id>")
def get_patient(patient_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT patient_id, name, email, phone, insurance_plan_code, completed_visits FROM patients WHERE patient_id=%s", (patient_id,))
        patient = cursor.fetchone()
        cursor.close()
    return jsonify(profile(patient)) if patient else error("NOT_FOUND", f"Patient {patient_id} was not found", 404)


@app.get("/api/patients/<int:patient_id>/appointments")
def patient_appointments(patient_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT patient_id, name, email, phone, insurance_plan_code, completed_visits FROM patients WHERE patient_id=%s", (patient_id,))
        patient = cursor.fetchone()
        cursor.close()
    if patient is None:
        return error("NOT_FOUND", f"Patient {patient_id} was not found", 404)
    try:
        response = requests.get(f"{SERVICE_URLS['appointment']}/api/appointments", params={"patient_id": patient_id}, timeout=20)
    except requests.RequestException:
        return error("SERVICE_UNAVAILABLE", "Appointment service is temporarily unavailable", 503)
    if response.status_code != 200:
        return error("SERVICE_UNAVAILABLE", "Appointment service is temporarily unavailable", 503)
    result = profile(patient)
    result["appointments"] = response.json()
    return jsonify(result)


@app.put("/api/patients/<int:patient_id>/visits")
def increment_visits(patient_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE patients SET completed_visits=completed_visits+1 WHERE patient_id=%s", (patient_id,))
        if cursor.rowcount == 0:
            cursor.close()
            return error("NOT_FOUND", f"Patient {patient_id} was not found", 404)
        conn.commit()
        cursor.execute("SELECT patient_id, name, email, phone, insurance_plan_code, completed_visits FROM patients WHERE patient_id=%s", (patient_id,))
        patient = cursor.fetchone()
        cursor.close()
    return jsonify(profile(patient))


if __name__ == "__main__":
    app.run(port=PORT)
