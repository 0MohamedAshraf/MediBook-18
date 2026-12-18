"""Exercise the deployed JSP/Servlet journey against running services."""

import os
import uuid

import requests


ROOT = os.getenv("MEDIBOOK_WEB_URL", "http://localhost:8080/medibook-18/")
session = requests.Session()


def page(method, path, expected=200, **kwargs):
    response = session.request(method, ROOT + path, timeout=90, **kwargs)
    assert response.status_code == expected, f"{path}: {response.status_code} {response.text[:500]}"
    return response


email = uuid.uuid4().hex[:12] + "@example.com"
password = "test1234"
registered = requests.post("http://localhost:5004/api/patients/register", timeout=30, json={
    "name": "Browser Check", "email": email, "phone": "01012345678", "password": password,
}).json()
patient_id = registered["patient_id"]
assert "Find a Doctor" in page("POST", "LoginServlet", data={"email": email, "password": password}).text
assert "Meet our specialists" in page("GET", "DoctorServlet").text
slots = requests.get("http://localhost:5002/api/doctors/1/slots", timeout=30).json()
assert len(slots) >= 2
first, second = slots[0], slots[1]
assert "Find a time" in page("GET", "SlotServlet?doctor_id=1").text
assert "Review your booking" in page("GET", f"QuoteServlet?doctor_id=1&slot_id={first['slot_id']}").text
confirmed = page("POST", "BookServlet", data={
    "doctor_id": 1, "slot_id": first["slot_id"], "reason": "Browser check",
})
assert "Appointment confirmed" in confirmed.text
appointments = requests.get(f"http://localhost:5001/api/appointments?patient_id={patient_id}", timeout=30).json()
appointment_id = appointments[0]["appointment_id"]
assert "Reschedule" in page("GET", "MyAppointmentsServlet").text

page("POST", "RescheduleServlet", data={"appointment_id": appointment_id, "new_slot_id": second["slot_id"]})
assert requests.get(f"http://localhost:5001/api/appointments/{appointment_id}", timeout=30).json()["slot_id"] == second["slot_id"]
page("POST", "CancelServlet", data={"appointment_id": appointment_id})
assert requests.get(f"http://localhost:5001/api/appointments/{appointment_id}", timeout=30).json()["status"] == "CANCELLED"

page("GET", f"QuoteServlet?doctor_id=1&slot_id={second['slot_id']}")
page("POST", "BookServlet", data={"doctor_id": 1, "slot_id": second["slot_id"], "reason": "Dashboard check"})
new_id = requests.get(f"http://localhost:5001/api/appointments?patient_id={patient_id}", timeout=30).json()[0]["appointment_id"]
dashboard = page("GET", f"DoctorDashboardServlet?doctor_id=1&date={second['slot_date']}")
assert "Mark completed" in dashboard.text
page("POST", "CompleteServlet", data={"appointment_id": new_id, "doctor_id": 1, "date": second["slot_date"]})
assert requests.get(f"http://localhost:5001/api/appointments/{new_id}", timeout=30).json()["status"] == "COMPLETED"
print("PASS: JSP login, doctor and slot browsing, quote, booking, appointments, reschedule, cancel, dashboard completion")
