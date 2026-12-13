import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from config import DB_CONFIG, PORT, SERVICE_URLS

app = Flask(__name__)


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(HTTPException)
def http_error(exc):
    return error("NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", exc.description, exc.code)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Appointment service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


def positive_id(value):
    return type(value) is int and value > 0


def service_call(service, method, path, payload=None):
    try:
        return requests.request(method, SERVICE_URLS[service] + path, json=payload, timeout=3)
    except requests.RequestException:
        return None


def appointment_json(row):
    for field in ("created_at", "updated_at"):
        if row.get(field) is not None:
            row[field] = row[field].isoformat()
    return row


def release_slot(slot_id):
    reply = service_call("doctor", "PUT", f"/api/slots/{slot_id}/release")
    if reply is None or reply.status_code != 200:
        app.logger.error("Failed to release slot %s after booking failure", slot_id)


@app.get("/health")
def health():
    return jsonify({"service": "appointment", "status": "UP"})


@app.post("/api/appointments/book")
def book():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not all(positive_id(data.get(key)) for key in ("patient_id", "doctor_id", "slot_id")) or not isinstance(data.get("reason"), str) or not data["reason"].strip() or len(data["reason"].strip()) > 255:
        return error("VALIDATION_ERROR", "Positive patient_id, doctor_id, slot_id and a reason of at most 255 characters are required", 400)
    patient_id, doctor_id, slot_id = (data[key] for key in ("patient_id", "doctor_id", "slot_id"))
    patient = service_call("patient", "GET", f"/api/patients/{patient_id}")
    if patient is None:
        return error("SERVICE_UNAVAILABLE", "Patient service is temporarily unavailable", 503)
    if patient.status_code == 404:
        return error("NOT_FOUND", f"Patient {patient_id} was not found", 404)
    if patient.status_code != 200:
        return error("SERVICE_UNAVAILABLE", "Patient service is temporarily unavailable", 503)
    slot_reply = service_call("doctor", "GET", f"/api/slots/{slot_id}")
    if slot_reply is None:
        return error("SERVICE_UNAVAILABLE", "Doctor service is temporarily unavailable", 503)
    if slot_reply.status_code == 404:
        return error("NOT_FOUND", f"Slot {slot_id} was not found", 404)
    if slot_reply.status_code != 200:
        return error("SERVICE_UNAVAILABLE", "Doctor service is temporarily unavailable", 503)
    slot = slot_reply.json()
    if slot["doctor_id"] != doctor_id:
        return error("VALIDATION_ERROR", "Slot does not belong to this doctor", 400)
    reserve = service_call("doctor", "PUT", f"/api/slots/{slot_id}/reserve")
    if reserve is None:
        return error("SERVICE_UNAVAILABLE", "Doctor service is temporarily unavailable", 503)
    if reserve.status_code == 409:
        return error("SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked", 409)
    if reserve.status_code != 200:
        return error("SERVICE_UNAVAILABLE", "Doctor service is temporarily unavailable", 503)
    appointment_id = None
    try:
        with mysql.connector.connect(**DB_CONFIG) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO appointments (patient_id, doctor_id, slot_id, reason, status) VALUES (%s,%s,%s,%s,'CONFIRMED')",
                           (patient_id, doctor_id, slot_id, data["reason"].strip()))
            appointment_id = cursor.lastrowid
            conn.commit()
            cursor.close()
    except Exception:
        release_slot(slot_id)
        raise
    invoice_reply = service_call("billing", "POST", "/api/billing/invoices", {
        "appointment_id": appointment_id, "patient_id": patient_id, "doctor_id": doctor_id,
    })
    if invoice_reply is None or invoice_reply.status_code != 201:
        try:
            with mysql.connector.connect(**DB_CONFIG) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE appointments SET status='CANCELLED' WHERE appointment_id=%s", (appointment_id,))
                conn.commit()
                cursor.close()
        finally:
            release_slot(slot_id)
        return error("SERVICE_UNAVAILABLE", "Billing failed; booking was rolled back", 503)
    doctor_reply = service_call("doctor", "GET", f"/api/doctors/{doctor_id}")
    doctor = doctor_reply.json() if doctor_reply is not None and doctor_reply.status_code == 200 else {"doctor_id": doctor_id, "name": "Doctor", "room": ""}
    notification_reply = service_call("notification", "POST", "/api/notifications/send", {"appointment_id": appointment_id, "type": "CONFIRMED"})
    invoice = invoice_reply.json()
    return jsonify({
        "appointment_id": appointment_id, "status": "CONFIRMED",
        "doctor": {key: doctor.get(key) for key in ("doctor_id", "name", "room")},
        "slot": {key: slot.get(key) for key in ("slot_id", "slot_date", "start_time")},
        "invoice": {key: invoice[key] for key in ("total", "insurance_covered", "booking_fee")},
        "notification": "SENT" if notification_reply is not None and notification_reply.status_code == 201 else "FAILED",
    }), 201


@app.get("/api/appointments/<int:appointment_id>")
def get_appointment(appointment_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, created_at, updated_at FROM appointments WHERE appointment_id=%s", (appointment_id,))
        row = cursor.fetchone()
        cursor.close()
    return jsonify(appointment_json(row)) if row else error("NOT_FOUND", f"Appointment {appointment_id} was not found", 404)


@app.get("/api/appointments")
def list_appointments():
    value = request.args.get("patient_id")
    if value is None or not value.isdecimal() or int(value) <= 0:
        return error("VALIDATION_ERROR", "Positive patient_id query parameter is required", 400)
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, created_at, updated_at FROM appointments WHERE patient_id=%s ORDER BY created_at DESC, appointment_id DESC", (int(value),))
        rows = cursor.fetchall()
        cursor.close()
    return jsonify([appointment_json(row) for row in rows])


if __name__ == "__main__":
    app.run(port=PORT, threaded=True)
