from decimal import Decimal, ROUND_HALF_UP

import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from config import BOOKING_FEE, DB_CONFIG, LOYALTY_DISCOUNT_PERCENT, LOYALTY_THRESHOLD, PORT, SERVICE_URLS

app = Flask(__name__)
CENT = Decimal("0.01")


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(HTTPException)
def http_error(exc):
    return error("NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", exc.description, exc.code)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Billing service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


def positive_id(value):
    return type(value) is int and value > 0


def money(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def json_money(value):
    return float(money(value))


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


def calculate(patient_id, doctor_id):
    doctor, failure = service_get("doctor", f"/api/doctors/{doctor_id}")
    if failure:
        return None, failure
    patient, failure = service_get("patient", f"/api/patients/{patient_id}")
    if failure:
        return None, failure
    plan_code = patient.get("insurance_plan_code")
    coverage = Decimal("0")
    cap = Decimal("0")
    if plan_code:
        with mysql.connector.connect(**DB_CONFIG) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT coverage_percent, max_coverage FROM insurance_plans WHERE plan_code=%s", (plan_code,))
            plan = cursor.fetchone()
            cursor.close()
        if plan is None:
            return None, error("NOT_FOUND", f"Insurance plan {plan_code} was not found", 404)
        coverage, cap = Decimal(plan["coverage_percent"]), Decimal(plan["max_coverage"])
    fee = money(doctor["consultation_fee"])
    discount = money(fee * LOYALTY_DISCOUNT_PERCENT / 100) if patient["completed_visits"] >= LOYALTY_THRESHOLD else money(0)
    after_discount = fee - discount
    insured = min(money(after_discount * coverage / 100), cap) if plan_code else money(0)
    booking_fee = money(BOOKING_FEE)
    return {
        "patient_id": patient_id, "doctor_id": doctor_id,
        "consultation_fee": json_money(fee), "loyalty_discount": json_money(discount),
        "insurance_plan": plan_code, "insurance_covered": json_money(insured),
        "booking_fee": json_money(booking_fee), "total": json_money(after_discount - insured + booking_fee),
    }, None


def invoice_json(row):
    for field in ("consultation_fee", "loyalty_discount", "insurance_covered", "booking_fee", "total"):
        row[field] = json_money(row[field])
    row["created_at"] = row["created_at"].isoformat()
    return row


@app.get("/health")
def health():
    return jsonify({"service": "billing", "status": "UP"})


@app.get("/api/billing/plans/<plan_code>")
def plan_details(plan_code):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT plan_code, plan_name, coverage_percent, max_coverage FROM insurance_plans WHERE plan_code=%s", (plan_code,))
        plan = cursor.fetchone()
        cursor.close()
    if plan is None:
        return error("NOT_FOUND", f"Insurance plan {plan_code} was not found", 404)
    plan["coverage_percent"] = json_money(plan["coverage_percent"])
    plan["max_coverage"] = json_money(plan["max_coverage"])
    return jsonify(plan)


@app.post("/api/billing/quote")
def quote():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not all(positive_id(data.get(key)) for key in ("patient_id", "doctor_id")):
        return error("VALIDATION_ERROR", "Positive patient_id and doctor_id are required", 400)
    result, failure = calculate(data["patient_id"], data["doctor_id"])
    return failure if failure else jsonify(result)


@app.post("/api/billing/invoices")
def create_invoice():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not all(positive_id(data.get(key)) for key in ("appointment_id", "patient_id", "doctor_id")):
        return error("VALIDATION_ERROR", "Positive appointment_id, patient_id and doctor_id are required", 400)
    appointment_id = data["appointment_id"]
    appointment, failure = service_get("appointment", f"/api/appointments/{appointment_id}")
    if failure:
        return failure
    if appointment["patient_id"] != data["patient_id"] or appointment["doctor_id"] != data["doctor_id"]:
        return error("VALIDATION_ERROR", "Invoice details do not match the appointment", 400)
    result, failure = calculate(data["patient_id"], data["doctor_id"])
    if failure:
        return failure
    try:
        with mysql.connector.connect(**DB_CONFIG) as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("INSERT INTO invoices (appointment_id, patient_id, consultation_fee, loyalty_discount, insurance_covered, booking_fee, total) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                           (appointment_id, data["patient_id"], result["consultation_fee"], result["loyalty_discount"], result["insurance_covered"], result["booking_fee"], result["total"]))
            conn.commit()
            cursor.execute("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
            invoice = cursor.fetchone()
            cursor.close()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == 1062:
            return error("INVOICE_EXISTS", "This appointment already has an invoice", 409)
        raise
    return jsonify(invoice_json(invoice)), 201


@app.get("/api/billing/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
        invoice = cursor.fetchone()
        cursor.close()
    return jsonify(invoice_json(invoice)) if invoice else error("NOT_FOUND", f"Invoice for appointment {appointment_id} was not found", 404)


@app.put("/api/billing/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    with mysql.connector.connect(**DB_CONFIG) as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("UPDATE invoices SET status='CANCELLED' WHERE appointment_id=%s AND status='ISSUED'", (appointment_id,))
        changed = cursor.rowcount
        if changed:
            conn.commit()
        cursor.execute("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
        invoice = cursor.fetchone()
        cursor.close()
    if not invoice:
        return error("NOT_FOUND", f"Invoice for appointment {appointment_id} was not found", 404)
    if not changed:
        return error("INVALID_STATUS", "Invoice is already cancelled", 409)
    return jsonify(invoice_json(invoice))


if __name__ == "__main__":
    app.run(port=PORT)
