"""Refresh the Phase 2 collection with Phase 3 workflow requests."""

import json
from pathlib import Path

path = Path(__file__).with_name("medibook-18.postman_collection.json")
collection = json.loads(path.read_text(encoding="utf-8-sig"))
collection["info"]["name"] = "MediBook-18 Phase 3"
folders = {folder["name"]: folder["item"] for folder in collection["item"]}


def add(folder, name, method, url, body=None, code=200):
    item = {
        "name": name,
        "request": {"method": method, "header": [], "url": url},
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": [
            f"pm.test('HTTP {code}', () => pm.response.to.have.status({code}));",
            "pm.test('JSON response', () => pm.response.to.be.json);",
        ]}}],
    }
    if body is not None:
        item["request"]["header"] = [{"key": "Content-Type", "value": "application/json"}]
        item["request"]["body"] = {"mode": "raw", "raw": body,
                                    "options": {"raw": {"language": "json"}}}
    if not any(existing["name"] == name for existing in folders[folder]):
        folders[folder].append(item)


add("Appointment Service", "Doctor dashboard by date", "GET",
    "{{appointment_url}}/api/appointments?doctor_id={{doctor_id}}&date={{appointment_date}}")
add("Appointment Service", "Cancel appointment", "PUT",
    "{{appointment_url}}/api/appointments/{{appointment_id}}/cancel")
add("Appointment Service", "Complete appointment", "PUT",
    "{{appointment_url}}/api/appointments/{{appointment_id}}/complete")
add("Appointment Service", "Reschedule appointment", "PUT",
    "{{appointment_url}}/api/appointments/{{appointment_id}}/reschedule",
    '{"new_slot_id": {{new_slot_id}}}')
add("Appointment Service", "Reschedule to another doctor's slot", "PUT",
    "{{appointment_url}}/api/appointments/{{appointment_id}}/reschedule",
    '{"new_slot_id": {{other_doctor_slot_id}}}', 400)
add("Appointment Service", "Repeat cancel returns INVALID_STATUS", "PUT",
    "{{appointment_url}}/api/appointments/{{appointment_id}}/cancel", code=409)
add("Appointment Service", "Cancel missing appointment", "PUT",
    "{{appointment_url}}/api/appointments/999999/cancel", code=404)
add("Appointment Service", "Invalid dashboard date", "GET",
    "{{appointment_url}}/api/appointments?doctor_id={{doctor_id}}&date=bad-date", code=400)
add("Billing Service", "Cancel invoice", "PUT",
    "{{billing_url}}/api/billing/invoices/{{appointment_id}}/cancel")
add("Patient Service", "Patient with appointments", "GET",
    "{{patient_url}}/api/patients/{{patient_id}}/appointments")
add("Patient Service", "Missing patient appointments", "GET",
    "{{patient_url}}/api/patients/999999/appointments", code=404)
for kind in ("CANCELLED", "COMPLETED", "RESCHEDULED"):
    add("Notification Service", f"Send {kind.lower()} notification", "POST",
        "{{notification_url}}/api/notifications/send",
        '{"appointment_id": {{appointment_id}}, "type": "' + kind + '"}', 201)

keys = {item["key"] for item in collection["variable"]}
for key, value in (("doctor_id", "1"), ("appointment_date", "2026-12-27"),
                   ("new_slot_id", "2"), ("other_doctor_slot_id", "5")):
    if key not in keys:
        collection["variable"].append({"key": key, "value": value})
    elif key == "other_doctor_slot_id":
        next(item for item in collection["variable"] if item["key"] == key)["value"] = value

path.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
