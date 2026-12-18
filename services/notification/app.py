import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from config import CLINIC_NAME, DB_CONFIG, PORT, SERVICE_URLS

app = Flask(__name__)
TYPES = {"CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED"}


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(HTTPException)
def http_error(exc):
    return error("NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", exc.description, exc.code)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Notification service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


def service_get(service, path):
    try:
        reply = requests.get(SERVICE_URLS[service] + path, timeout=20)
    except requests.RequestException:
        return None, error("SERVICE_UNAVAILABLE", f"{service.title()} service is temporarily unavailable", 503)
    if reply.status_code == 404:
        return None, error("NOT_FOUND", f"Requested {service} record was not found", 404)
    if reply.status_code != 200:
        return None, error("SERVICE_UNAVAILABLE", f"{service.title()} service is temporarily unavailable", 503)
    return reply.json(), None


@app.get("/health")
def health():
    return jsonify({"service": "notification", "status": "UP"})


@app.post("/api/notifications/send")
def send():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or type(data.get("appointment_id")) is not int or data["appointment_id"] <= 0 or data.get("type") not in TYPES:
        return error("VALIDATION_ERROR", "Positive appointment_id and valid type are required", 400)
    appointment_id, kind = data["appointment_id"], data["type"]
    appointment, failure = service_get("appointment", f"/api/appointments/{appointment_id}")
    if failure:
        return failure
    patient, failure = service_get("patient", f"/api/patients/{appointment['patient_id']}")
    if failure:
        return failure
    doctor, failure = service_get("doctor", f"/api/doctors/{appointment['doctor_id']}")
    if failure:
        return failure
    slot, failure = service_get("doctor", f"/api/slots/{appointment['slot_id']}")
    if failure:
        return failure
    amount = ""
    if kind == "CONFIRMED":
        invoice, failure = service_get("billing", f"/api/billing/invoices/{appointment_id}")
        if failure:
            return failure
        amount = f" Amount due: {invoice['total']:.2f} EGP."
    date, time = slot["slot_date"], slot["start_time"]
    subject = f"[{CLINIC_NAME}] Appointment #{appointment_id} {kind.lower()}"
    email = (f"EMAIL TO: {patient['email']}\nSubject: {subject}\nBody: Dear {patient['name']}, "
             f"your appointment with {doctor['name']} is on {date} at {time}, room {doctor['room']}.{amount}")
    sms = (f"SMS TO: {patient['phone']} | {CLINIC_NAME}: Appt #{appointment_id} "
           f"{kind.lower()} {date} {time}." + (f" Pay {invoice['total']:.2f} EGP." if kind == "CONFIRMED" else ""))
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor()
        cursor.executemany("INSERT INTO notification_log (appointment_id, patient_id, channel, type, message) VALUES (%s,%s,%s,%s,%s)",
                           [(appointment_id, appointment["patient_id"], "EMAIL", kind, email),
                            (appointment_id, appointment["patient_id"], "SMS", kind, sms)])
        conn.commit()
        cursor.close()
    print(email, flush=True)
    print(sms, flush=True)
    return jsonify({"logged": 2}), 201


@app.get("/api/notifications")
def list_notifications():
    value = request.args.get("patient_id")
    if value is None or not value.isdecimal() or int(value) <= 0:
        return error("VALIDATION_ERROR", "Positive patient_id query parameter is required", 400)
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT notification_id, appointment_id, patient_id, channel, type, message, sent_at FROM notification_log WHERE patient_id=%s ORDER BY sent_at DESC, notification_id DESC", (int(value),))
        rows = cursor.fetchall()
        cursor.close()
    for row in rows:
        row["sent_at"] = row["sent_at"].isoformat()
    return jsonify(rows)


if __name__ == "__main__":
    app.run(port=PORT)
