from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from config import PORT

app = Flask(__name__)


@app.errorhandler(HTTPException)
def http_error(exc):
    return jsonify({"error": {"code": "NOT_FOUND" if exc.code == 404 else "VALIDATION_ERROR", "message": exc.description}}), exc.code


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Appointment service error")
    return jsonify({"error": {"code": "SERVICE_UNAVAILABLE", "message": "This service is temporarily unavailable, please try again"}}), 503


@app.get("/health")
def health():
    return jsonify({"service": "appointment", "status": "UP"})


if __name__ == "__main__":
    app.run(port=PORT)
