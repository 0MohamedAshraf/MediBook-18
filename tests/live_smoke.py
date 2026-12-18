"""Run against seeded, running services to check the complete API journey."""

import uuid

import requests


BASE = {"appointment": "http://localhost:5001", "doctor": "http://localhost:5002",
        "billing": "http://localhost:5003", "patient": "http://localhost:5004",
        "notification": "http://localhost:5005"}


def call(service, method, path, expected=200, **kwargs):
    response = requests.request(method, BASE[service] + path, timeout=75, **kwargs)
    assert response.status_code == expected, f"{service} {path}: {response.status_code} {response.text}"
    return response.json()


name = "Phase3 " + uuid.uuid4().hex[:8]
email = uuid.uuid4().hex[:12] + "@example.com"
patient = call("patient", "POST", "/api/patients/register", 201, json={
    "name": name, "email": email, "phone": "01012345678", "password": "test1234",
    "insurance_plan_code": "GOLD",
})
patient_id = patient["patient_id"]
assert call("patient", "POST", "/api/patients/login", json={"email": email, "password": "test1234"})["patient_id"] == patient_id
doctor_id = 1
slots = call("doctor", "GET", f"/api/doctors/{doctor_id}/slots")
assert len(slots) >= 2, "Need two available slots for the same doctor"
first, second = slots[0]["slot_id"], slots[1]["slot_id"]
quote = call("billing", "POST", "/api/billing/quote", json={"patient_id": patient_id, "doctor_id": doctor_id})
assert quote["booking_fee"] == 38.0


def book(slot_id):
    return call("appointment", "POST", "/api/appointments/book", 201, json={
        "patient_id": patient_id, "doctor_id": doctor_id, "slot_id": slot_id, "reason": "Phase 3 check",
    })


booking = book(first)
appointment_id = booking["appointment_id"]
assert booking["invoice"]["total"] == quote["total"]
assert call("billing", "GET", f"/api/billing/invoices/{appointment_id}")["status"] == "ISSUED"
assert any(a["appointment_id"] == appointment_id for a in call("patient", "GET", f"/api/patients/{patient_id}/appointments")["appointments"])
dashboard = call("appointment", "GET", f"/api/appointments?doctor_id={doctor_id}&date={slots[0]['slot_date']}")
assert any(a["appointment_id"] == appointment_id and a["patient_name"] == name for a in dashboard)

rescheduled = call("appointment", "PUT", f"/api/appointments/{appointment_id}/reschedule", json={"new_slot_id": second})
assert rescheduled["slot_id"] == second
assert call("doctor", "GET", f"/api/slots/{first}")["status"] == "AVAILABLE"
assert call("billing", "GET", f"/api/billing/invoices/{appointment_id}")["total"] == quote["total"]

cancelled = call("appointment", "PUT", f"/api/appointments/{appointment_id}/cancel")
assert cancelled["status"] == "CANCELLED"
assert call("doctor", "GET", f"/api/slots/{second}")["status"] == "AVAILABLE"
assert call("billing", "GET", f"/api/billing/invoices/{appointment_id}")["status"] == "CANCELLED"
call("appointment", "PUT", f"/api/appointments/{appointment_id}/cancel", 409)

rebooked = book(second)
completed = call("appointment", "PUT", f"/api/appointments/{rebooked['appointment_id']}/complete")
assert completed["status"] == "COMPLETED"
assert call("patient", "GET", f"/api/patients/{patient_id}")["completed_visits"] == 1
call("appointment", "PUT", f"/api/appointments/{rebooked['appointment_id']}/complete", 409)
notifications = call("notification", "GET", f"/api/notifications?patient_id={patient_id}")
assert len(notifications) >= 8
print("PASS: register, login, quote, book, invoice, patient list, dashboard, reschedule, cancel, rebook, complete, notifications")
