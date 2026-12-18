from datetime import date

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
        return requests.request(method, SERVICE_URLS[service] + path, json=payload, timeout=20)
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


def service_error(service):
    return error("SERVICE_UNAVAILABLE", f"{service.title()} service is temporarily unavailable", 503)


def load_appointment(appointment_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, created_at, updated_at FROM appointments WHERE appointment_id=%s", (appointment_id,))
        row = cursor.fetchone()
        cursor.close()
    return row


def set_status(appointment_id, expected, desired):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE appointments SET status=%s WHERE appointment_id=%s AND status=%s", (desired, appointment_id, expected))
        changed = cursor.rowcount
        conn.commit()
        cursor.close()
    return changed == 1


def notify(appointment_id, kind):
    reply = service_call("notification", "POST", "/api/notifications/send", {"appointment_id": appointment_id, "type": kind})
    if reply is None or reply.status_code != 201:
        app.logger.warning("Notification %s failed for appointment %s", kind, appointment_id)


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
    if invoice_reply is None:
        # Billing can commit just before the HTTP request times out.
        existing_invoice = service_call("billing", "GET", f"/api/billing/invoices/{appointment_id}")
        if existing_invoice is not None and existing_invoice.status_code == 200 and existing_invoice.json().get("status") == "ISSUED":
            invoice_reply = existing_invoice
    if invoice_reply is None or invoice_reply.status_code not in (200, 201):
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
    row = load_appointment(appointment_id)
    return jsonify(appointment_json(row)) if row else error("NOT_FOUND", f"Appointment {appointment_id} was not found", 404)


@app.get("/api/appointments")
def list_appointments():
    patient_value = request.args.get("patient_id")
    doctor_value = request.args.get("doctor_id")
    day = request.args.get("date")
    if patient_value is not None and patient_value.isdecimal() and int(patient_value) > 0 and doctor_value is None and day is None:
        field, value = "patient_id", int(patient_value)
    elif doctor_value is not None and doctor_value.isdecimal() and int(doctor_value) > 0 and day is not None and patient_value is None:
        try:
            date.fromisoformat(day)
        except ValueError:
            return error("VALIDATION_ERROR", "Date must use YYYY-MM-DD", 400)
        field, value = "doctor_id", int(doctor_value)
    else:
        return error("VALIDATION_ERROR", "Use patient_id or doctor_id with date", 400)
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, created_at, updated_at FROM appointments WHERE {field}=%s ORDER BY created_at DESC, appointment_id DESC", (value,))
        rows = cursor.fetchall()
        cursor.close()
    if field == "doctor_id":
        filtered = []
        for row in rows:
            slot = service_call("doctor", "GET", f"/api/slots/{row['slot_id']}")
            if slot is None or slot.status_code != 200:
                return service_error("doctor")
            if slot.json()["slot_date"] == day:
                patient = service_call("patient", "GET", f"/api/patients/{row['patient_id']}")
                if patient is None or patient.status_code != 200:
                    return service_error("patient")
                row["patient_name"] = patient.json()["name"]
                row["slot"] = slot.json()
                filtered.append(row)
        rows = filtered
    return jsonify([appointment_json(row) for row in rows])


@app.put("/api/appointments/<int:appointment_id>/cancel")
def cancel(appointment_id):
    row = load_appointment(appointment_id)
    if row is None:
        return error("NOT_FOUND", f"Appointment {appointment_id} was not found", 404)
    if not set_status(appointment_id, "CONFIRMED", "CANCELLED"):
        return error("INVALID_STATUS", "Only a confirmed appointment can be cancelled", 409)
    released = service_call("doctor", "PUT", f"/api/slots/{row['slot_id']}/release")
    if released is None or released.status_code != 200:
        set_status(appointment_id, "CANCELLED", "CONFIRMED")
        return service_error("doctor")
    cancelled = service_call("billing", "PUT", f"/api/billing/invoices/{appointment_id}/cancel")
    if cancelled is None or cancelled.status_code != 200:
        reserved = service_call("doctor", "PUT", f"/api/slots/{row['slot_id']}/reserve")
        if reserved is not None and reserved.status_code == 200:
            set_status(appointment_id, "CANCELLED", "CONFIRMED")
        return service_error("billing")
    notify(appointment_id, "CANCELLED")
    return jsonify(appointment_json(load_appointment(appointment_id)))


@app.put("/api/appointments/<int:appointment_id>/complete")
def complete(appointment_id):
    row = load_appointment(appointment_id)
    if row is None:
        return error("NOT_FOUND", f"Appointment {appointment_id} was not found", 404)
    if not set_status(appointment_id, "CONFIRMED", "COMPLETED"):
        return error("INVALID_STATUS", "Only a confirmed appointment can be completed", 409)
    visits = service_call("patient", "PUT", f"/api/patients/{row['patient_id']}/visits")
    if visits is None or visits.status_code != 200:
        set_status(appointment_id, "COMPLETED", "CONFIRMED")
        return service_error("patient")
    notify(appointment_id, "COMPLETED")
    return jsonify(appointment_json(load_appointment(appointment_id)))


@app.put("/api/appointments/<int:appointment_id>/reschedule")
def reschedule(appointment_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not positive_id(data.get("new_slot_id")):
        return error("VALIDATION_ERROR", "Positive new_slot_id is required", 400)
    row = load_appointment(appointment_id)
    if row is None:
        return error("NOT_FOUND", f"Appointment {appointment_id} was not found", 404)
    if row["status"] != "CONFIRMED":
        return error("INVALID_STATUS", "Only a confirmed appointment can be rescheduled", 409)
    new_slot_id = data["new_slot_id"]
    if new_slot_id == row["slot_id"]:
        return error("VALIDATION_ERROR", "Choose a different slot", 400)
    slot = service_call("doctor", "GET", f"/api/slots/{new_slot_id}")
    if slot is None:
        return service_error("doctor")
    if slot.status_code == 404:
        return error("NOT_FOUND", f"Slot {new_slot_id} was not found", 404)
    if slot.status_code != 200:
        return service_error("doctor")
    if slot.json()["doctor_id"] != row["doctor_id"]:
        return error("VALIDATION_ERROR", "New slot must belong to the same doctor", 400)
    reserved = service_call("doctor", "PUT", f"/api/slots/{new_slot_id}/reserve")
    if reserved is None:
        return service_error("doctor")
    if reserved.status_code == 409:
        return error("SLOT_NOT_AVAILABLE", f"Slot {new_slot_id} is already booked", 409)
    if reserved.status_code != 200:
        return service_error("doctor")
    released = service_call("doctor", "PUT", f"/api/slots/{row['slot_id']}/release")
    if released is None or released.status_code != 200:
        release_slot(new_slot_id)
        return service_error("doctor")
    try:
        with mysql.connector.connect(**DB_CONFIG) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE appointments SET slot_id=%s WHERE appointment_id=%s AND status='CONFIRMED' AND slot_id=%s", (new_slot_id, appointment_id, row["slot_id"]))
            changed = cursor.rowcount
            conn.commit()
            cursor.close()
        if changed != 1:
            raise RuntimeError("Appointment changed during reschedule")
    except Exception:
        old_reserved = service_call("doctor", "PUT", f"/api/slots/{row['slot_id']}/reserve")
        if old_reserved is not None and old_reserved.status_code == 200:
            release_slot(new_slot_id)
        raise
    notify(appointment_id, "RESCHEDULED")
    return jsonify(appointment_json(load_appointment(appointment_id)))


if __name__ == "__main__":
    app.run(port=PORT, threaded=True)
