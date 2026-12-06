from datetime import datetime, timedelta
from decimal import Decimal

import mysql.connector
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from config import DB_CONFIG, PORT

app = Flask(__name__)


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(HTTPException)
def http_error(exc):
    return error("NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", exc.description, exc.code)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Doctor service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


def doctor_json(row):
    row["consultation_fee"] = float(Decimal(row["consultation_fee"]).quantize(Decimal("0.01")))
    return row


def slot_json(row):
    row["slot_date"] = row["slot_date"].isoformat()
    time = row["start_time"]
    row["start_time"] = (datetime.min + time).strftime("%H:%M") if isinstance(time, timedelta) else time.strftime("%H:%M")
    return row


def get_doctor(cursor, doctor_id):
    cursor.execute("SELECT doctor_id, name, specialty, consultation_fee, room FROM doctors WHERE doctor_id=%s", (doctor_id,))
    return cursor.fetchone()


@app.get("/health")
def health():
    return jsonify({"service": "doctor", "status": "UP"})


@app.get("/api/doctors")
def doctors():
    specialty = request.args.get("specialty")
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        if specialty:
            cursor.execute("SELECT doctor_id, name, specialty, consultation_fee, room FROM doctors WHERE specialty=%s ORDER BY doctor_id", (specialty,))
        else:
            cursor.execute("SELECT doctor_id, name, specialty, consultation_fee, room FROM doctors ORDER BY doctor_id")
        rows = cursor.fetchall()
        cursor.close()
    return jsonify([doctor_json(row) for row in rows])


@app.get("/api/doctors/<int:doctor_id>")
def doctor_details(doctor_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        doctor = get_doctor(cursor, doctor_id)
        cursor.close()
    return jsonify(doctor_json(doctor)) if doctor else error("NOT_FOUND", f"Doctor {doctor_id} was not found", 404)


@app.get("/api/doctors/<int:doctor_id>/slots")
def available_slots(doctor_id):
    date = request.args.get("date")
    if date:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return error("VALIDATION_ERROR", "Date must use YYYY-MM-DD", 400)
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        if get_doctor(cursor, doctor_id) is None:
            cursor.close()
            return error("NOT_FOUND", f"Doctor {doctor_id} was not found", 404)
        if date:
            cursor.execute("SELECT slot_id, doctor_id, slot_date, start_time, status FROM slots WHERE doctor_id=%s AND status='AVAILABLE' AND slot_date=%s ORDER BY slot_date, start_time", (doctor_id, date))
        else:
            cursor.execute("SELECT slot_id, doctor_id, slot_date, start_time, status FROM slots WHERE doctor_id=%s AND status='AVAILABLE' ORDER BY slot_date, start_time", (doctor_id,))
        rows = cursor.fetchall()
        cursor.close()
    return jsonify([slot_json(row) for row in rows])


@app.get("/api/slots/<int:slot_id>")
def slot_details(slot_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT slot_id, doctor_id, slot_date, start_time, status FROM slots WHERE slot_id=%s", (slot_id,))
        slot = cursor.fetchone()
        cursor.close()
    return jsonify(slot_json(slot)) if slot else error("NOT_FOUND", f"Slot {slot_id} was not found", 404)


def change_slot(slot_id, desired):
    old = "AVAILABLE" if desired == "BOOKED" else "BOOKED"
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        if desired == "BOOKED":
            cursor.execute("UPDATE slots SET status='BOOKED' WHERE slot_id=%s AND status='AVAILABLE'", (slot_id,))
        else:
            cursor.execute("UPDATE slots SET status='AVAILABLE' WHERE slot_id=%s AND status='BOOKED'", (slot_id,))
        changed = cursor.rowcount
        if changed:
            conn.commit()
            cursor.execute("SELECT slot_id, doctor_id, slot_date, start_time, status FROM slots WHERE slot_id=%s", (slot_id,))
            slot = cursor.fetchone()
            cursor.close()
            return jsonify(slot_json(slot))
        cursor.execute("SELECT slot_id FROM slots WHERE slot_id=%s", (slot_id,))
        exists = cursor.fetchone() is not None
        cursor.close()
    if not exists:
        return error("NOT_FOUND", f"Slot {slot_id} was not found", 404)
    if desired == "BOOKED":
        return error("SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked", 409)
    return error("INVALID_STATUS", f"Slot {slot_id} is already available", 409)


@app.put("/api/slots/<int:slot_id>/reserve")
def reserve(slot_id):
    return change_slot(slot_id, "BOOKED")


@app.put("/api/slots/<int:slot_id>/release")
def release(slot_id):
    return change_slot(slot_id, "AVAILABLE")


if __name__ == "__main__":
    app.run(port=PORT, threaded=True)
