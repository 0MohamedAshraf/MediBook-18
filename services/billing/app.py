from decimal import Decimal

import mysql.connector
from flask import Flask, jsonify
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
    app.logger.exception("Billing service error")
    return error("SERVICE_UNAVAILABLE", "This service is temporarily unavailable, please try again", 503)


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
    plan["coverage_percent"] = float(Decimal(plan["coverage_percent"]).quantize(Decimal("0.01")))
    plan["max_coverage"] = float(Decimal(plan["max_coverage"]).quantize(Decimal("0.01")))
    return jsonify(plan)


if __name__ == "__main__":
    app.run(port=PORT)
