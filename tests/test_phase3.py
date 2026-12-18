"""Phase 3 workflow and failure tests; run with unittest discovery."""

import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

from test_phase2 import load_service, reply


def appointment(status="CONFIRMED", slot_id=2):
    return {"appointment_id": 15, "patient_id": 3, "doctor_id": 1,
            "slot_id": slot_id, "reason": "Checkup", "status": status,
            "created_at": datetime(2026, 12, 18), "updated_at": datetime(2026, 12, 18)}


class AppointmentPhase3Tests(unittest.TestCase):
    def setUp(self):
        self.service = load_service("appointment")

    def test_invoice_timeout_after_commit_keeps_booking_consistent(self):
        service = self.service
        calls = []

        def downstream(name, method, path, payload=None):
            calls.append((name, method, path))
            if path == "/api/billing/invoices" and method == "POST":
                return None
            if path == "/api/billing/invoices/15":
                return reply(200, {"status": "ISSUED", "total": 158.0,
                                   "insurance_covered": 480.0, "booking_fee": 38.0})
            if path == "/api/slots/2":
                return reply(200, {"slot_id": 2, "doctor_id": 1,
                                   "slot_date": "2026-12-27", "start_time": "10:30"})
            if path == "/api/doctors/1":
                return reply(200, {"doctor_id": 1, "name": "Dr. Mona", "room": "A-101"})
            return reply(200)

        cursor = MagicMock(lastrowid=15)
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(service, "service_call", side_effect=downstream), \
             patch.object(service.mysql.connector, "connect", return_value=connection):
            with service.app.test_client() as client:
                result = client.post("/api/appointments/book", json={
                    "patient_id": 3, "doctor_id": 1, "slot_id": 2, "reason": "Checkup",
                })
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.json["status"], "CONFIRMED")
        self.assertNotIn(("doctor", "PUT", "/api/slots/2/release"), calls)

    def test_cancel_releases_slot_cancels_invoice_and_survives_notification_failure(self):
        service = self.service
        state = appointment()
        calls = []

        def change(_id, old, new):
            if state["status"] != old:
                return False
            state["status"] = new
            return True

        def downstream(name, method, path, payload=None):
            calls.append((name, method, path))
            if name == "notification":
                return None
            return reply(200)

        with patch.object(service, "load_appointment", side_effect=lambda _id: state.copy()), \
             patch.object(service, "set_status", side_effect=change), \
             patch.object(service, "service_call", side_effect=downstream):
            with service.app.test_client() as client:
                result = client.put("/api/appointments/15/cancel")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["status"], "CANCELLED")
        self.assertEqual(calls, [
            ("doctor", "PUT", "/api/slots/2/release"),
            ("billing", "PUT", "/api/billing/invoices/15/cancel"),
            ("notification", "POST", "/api/notifications/send"),
        ])

    def test_cancel_reverts_status_if_doctor_unavailable(self):
        service = self.service
        with patch.object(service, "load_appointment", return_value=appointment()), \
             patch.object(service, "set_status", side_effect=[True, True]) as status, \
             patch.object(service, "service_call", return_value=None):
            with service.app.test_client() as client:
                result = client.put("/api/appointments/15/cancel")
        self.assertEqual(result.status_code, 503)
        self.assertEqual(status.call_args_list[-1].args, (15, "CANCELLED", "CONFIRMED"))

    def test_complete_increments_visits_and_rejects_repeat(self):
        service = self.service
        state = appointment()

        def change(_id, old, new):
            if state["status"] != old:
                return False
            state["status"] = new
            return True

        with patch.object(service, "load_appointment", side_effect=lambda _id: state.copy()), \
             patch.object(service, "set_status", side_effect=change), \
             patch.object(service, "service_call", return_value=reply(200)) as call:
            with service.app.test_client() as client:
                first = client.put("/api/appointments/15/complete")
                second = client.put("/api/appointments/15/complete")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 409)
        self.assertIn(("patient", "PUT", "/api/patients/3/visits"), [c.args[:3] for c in call.call_args_list])

    def test_complete_reverts_status_when_patient_service_is_down(self):
        service = self.service
        with patch.object(service, "load_appointment", return_value=appointment()), \
             patch.object(service, "set_status", side_effect=[True, True]) as status, \
             patch.object(service, "service_call", return_value=None):
            with service.app.test_client() as client:
                result = client.put("/api/appointments/15/complete")
        self.assertEqual(result.status_code, 503)
        self.assertEqual(status.call_args_list[-1].args, (15, "COMPLETED", "CONFIRMED"))

    def test_reschedule_reserves_new_then_releases_old_and_keeps_invoice(self):
        service = self.service
        state = appointment()
        calls = []

        def downstream(name, method, path, payload=None):
            calls.append((name, method, path))
            if path == "/api/slots/4":
                return reply(200, {"slot_id": 4, "doctor_id": 1})
            return reply(200)

        cursor = MagicMock(rowcount=1)
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor

        def load(_id):
            result = state.copy()
            if any("UPDATE appointments SET slot_id" in c.args[0] for c in cursor.execute.call_args_list):
                result["slot_id"] = 4
            return result

        with patch.object(service, "load_appointment", side_effect=load), \
             patch.object(service, "service_call", side_effect=downstream), \
             patch.object(service.mysql.connector, "connect", return_value=connection):
            with service.app.test_client() as client:
                result = client.put("/api/appointments/15/reschedule", json={"new_slot_id": 4})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["slot_id"], 4)
        self.assertEqual(calls[1:3], [("doctor", "PUT", "/api/slots/4/reserve"),
                                      ("doctor", "PUT", "/api/slots/2/release")])
        self.assertFalse(any(name == "billing" for name, _, _ in calls))

    def test_reschedule_rejects_slot_of_another_doctor(self):
        service = self.service
        with patch.object(service, "load_appointment", return_value=appointment()), \
             patch.object(service, "service_call", return_value=reply(200, {"doctor_id": 9})) as call:
            with service.app.test_client() as client:
                result = client.put("/api/appointments/15/reschedule", json={"new_slot_id": 4})
        self.assertEqual(result.status_code, 400)
        self.assertEqual(call.call_count, 1)

    def test_doctor_date_filter_includes_patient_names(self):
        service = self.service
        cursor = MagicMock()
        cursor.fetchall.return_value = [appointment(slot_id=2), appointment(slot_id=4)]
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor

        def downstream(name, method, path, payload=None):
            if path == "/api/slots/2":
                return reply(200, {"slot_date": "2026-12-27", "start_time": "10:30"})
            if path == "/api/slots/4":
                return reply(200, {"slot_date": "2026-12-28", "start_time": "10:30"})
            return reply(200, {"name": "Sara"})

        with patch.object(service.mysql.connector, "connect", return_value=connection), \
             patch.object(service, "service_call", side_effect=downstream):
            with service.app.test_client() as client:
                result = client.get("/api/appointments?doctor_id=1&date=2026-12-27")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(len(result.json), 1)
        self.assertEqual(result.json[0]["patient_name"], "Sara")


class PatientPhase3Tests(unittest.TestCase):
    def setUp(self):
        self.service = load_service("patient")

    def test_profile_contains_appointments(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = {"patient_id": 3, "name": "Sara", "email": "s@example.com",
                                        "phone": "01012345678", "insurance_plan_code": None, "completed_visits": 1}
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(self.service.mysql.connector, "connect", return_value=connection), \
             patch.object(self.service.requests, "get", return_value=reply(200, [{"appointment_id": 15}])):
            with self.service.app.test_client() as client:
                result = client.get("/api/patients/3/appointments")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json["appointments"], [{"appointment_id": 15}])


class IntegrationConfigurationTests(unittest.TestCase):
    def test_notification_can_reach_billing_for_confirmed_message(self):
        service = load_service("notification")
        self.assertIn("billing", service.SERVICE_URLS)


if __name__ == "__main__":
    unittest.main()
