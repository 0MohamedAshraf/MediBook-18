import os

TEAM_NUMBER = 18
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + TEAM_NUMBER % 3
LOYALTY_DISCOUNT_PERCENT = 10
PORT = 5004
SERVICE_URLS = {
    "appointment": os.getenv("APPOINTMENT_SERVICE_URL", "http://127.0.0.1:5001"),
    "doctor": os.getenv("DOCTOR_SERVICE_URL", "http://127.0.0.1:5002"),
    "billing": os.getenv("BILLING_SERVICE_URL", "http://127.0.0.1:5003"),
    "patient": os.getenv("PATIENT_SERVICE_URL", "http://127.0.0.1:5004"),
    "notification": os.getenv("NOTIFICATION_SERVICE_URL", "http://127.0.0.1:5005"),
}
DB_CONFIG = {
    "host": os.getenv("CLINIC_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("CLINIC_DB_PORT", "3306")),
    "database": "clinic_system",
    "user": os.getenv("CLINIC_DB_USER", "clinic_user"),
    "password": os.getenv("CLINIC_DB_PASSWORD", ""),
}
