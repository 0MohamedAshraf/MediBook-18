"""Focused Phase 2 tests; run with: python -m unittest discover -s tests."""

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


ROOT = Path(__file__).resolve().parents[1]


def load_service(name):
    directory = ROOT / "services" / name
    spec = importlib.util.spec_from_file_location("config", directory / "config.py")
    config = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config)
    sys.modules["config"] = config
    spec = importlib.util.spec_from_file_location(f"phase2_{name}", directory / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reply(status, payload=None):
    result = MagicMock(status_code=status)
    result.json.return_value = payload or {}
    return result


class BillingTests(unittest.TestCase):
    def setUp(self):
        self.service = load_service("billing")

    def test_quote_applies_loyalty_then_insurance_cap(self):
        service = self.service
        doctor = {"consultation_fee": 600}
        patient = {"completed_visits": 3, "insurance_plan_code": "GOLD"}
        cursor = MagicMock()
        cursor.fetchone.return_value = {"coverage_percent": 80, "max_coverage": 500}
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(service, "service_get", side_effect=[(doctor, None), (patient, None)]), \
             patch.object(service.mysql.connector, "connect", return_value=connection):
            result, failure = service.calculate(1, 1)
        self.assertIsNone(failure)
        self.assertEqual(result["loyalty_discount"], 60.0)
        self.assertEqual(result["insurance_covered"], 432.0)
        self.assertEqual(result["booking_fee"], 38.0)
        self.assertEqual(result["total"], 146.0)

    def test_quote_rejects_missing_ids(self):
        with self.service.app.test_client() as client:
            response = client.post("/api/billing/quote", json={"patient_id": 1})
        self.assertEqual(response.status_code, 400)


class AppointmentTests(unittest.TestCase):
    def setUp(self):
        self.service = load_service("appointment")

    def test_invoice_failure_cancels_appointment_and_releases_slot(self):
        service = self.service
        slot = {"slot_id": 2, "doctor_id": 1, "slot_date": "2026-12-27", "start_time": "10:30"}
        calls = []

        def call(target, method, path, payload=None):
            calls.append((target, method, path))
            if path == "/api/patients/3":
                return reply(200, {"patient_id": 3})
            if path == "/api/slots/2":
                return reply(200, slot)
            if path.endswith("/reserve") or path.endswith("/release"):
                return reply(200)
            if path == "/api/billing/invoices":
                return reply(503)
            raise AssertionError(path)

        cursor = MagicMock(lastrowid=15)
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(service, "service_call", side_effect=call), \
             patch.object(service.mysql.connector, "connect", return_value=connection):
            with service.app.test_client() as client:
                response = client.post("/api/appointments/book", json={
                    "patient_id": 3, "doctor_id": 1, "slot_id": 2, "reason": "Checkup",
                })
        self.assertEqual(response.status_code, 503)
        self.assertIn(("doctor", "PUT", "/api/slots/2/release"), calls)
        self.assertTrue(any("UPDATE appointments SET status='CANCELLED'" in item.args[0] for item in cursor.execute.call_args_list))

    def test_invalid_reason_does_not_call_other_services(self):
        with patch.object(self.service, "service_call") as call:
            with self.service.app.test_client() as client:
                response = client.post("/api/appointments/book", json={
                    "patient_id": 3, "doctor_id": 1, "slot_id": 2, "reason": "",
                })
        self.assertEqual(response.status_code, 400)
        call.assert_not_called()

    def test_notification_failure_keeps_confirmed_booking(self):
        service = self.service
        slot = {"slot_id": 2, "doctor_id": 1, "slot_date": "2026-12-27", "start_time": "10:30"}
        calls = []

        def call(target, method, path, payload=None):
            calls.append(path)
            if path == "/api/patients/3":
                return reply(200, {"patient_id": 3})
            if path == "/api/slots/2":
                return reply(200, slot)
            if path.endswith("/reserve"):
                return reply(200)
            if path == "/api/billing/invoices":
                return reply(201, {"total": 146.0, "insurance_covered": 432.0, "booking_fee": 38.0})
            if path == "/api/doctors/1":
                return reply(200, {"doctor_id": 1, "name": "Dr. Mona Khaled", "room": "A-101"})
            if path == "/api/notifications/send":
                return None
            raise AssertionError(path)

        cursor = MagicMock(lastrowid=15)
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(service, "service_call", side_effect=call), \
             patch.object(service.mysql.connector, "connect", return_value=connection):
            with service.app.test_client() as client:
                response = client.post("/api/appointments/book", json={
                    "patient_id": 3, "doctor_id": 1, "slot_id": 2, "reason": "Checkup",
                })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["notification"], "FAILED")
        self.assertNotIn("/api/slots/2/release", calls)


class NotificationTests(unittest.TestCase):
    def test_confirmed_send_logs_email_and_sms(self):
        service = load_service("notification")
        records = [
            ({"patient_id": 3, "doctor_id": 1, "slot_id": 2}, None),
            ({"name": "Sara", "email": "sara@example.com", "phone": "01098765432"}, None),
            ({"name": "Dr. Mona Khaled", "room": "A-101"}, None),
            ({"slot_date": "2026-12-27", "start_time": "10:30"}, None),
            ({"total": 146.0}, None),
        ]
        cursor = MagicMock()
        connection = MagicMock()
        connection.__enter__.return_value.cursor.return_value = cursor
        with patch.object(service, "service_get", side_effect=records), \
             patch.object(service.mysql.connector, "connect", return_value=connection), \
             patch("builtins.print"):
            with service.app.test_client() as client:
                response = client.post("/api/notifications/send", json={"appointment_id": 15, "type": "CONFIRMED"})
        self.assertEqual(response.status_code, 201)
        rows = cursor.executemany.call_args.args[1]
        self.assertEqual([row[2] for row in rows], ["EMAIL", "SMS"])
        self.assertIn("146.00 EGP", rows[0][4])


class ExistingServiceTests(unittest.TestCase):
    def test_all_five_health_routes_still_respond(self):
        for name in ("appointment", "doctor", "billing", "patient", "notification"):
            with self.subTest(service=name):
                service = load_service(name)
                with service.app.test_client() as client:
                    response = client.get("/health")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json, {"service": name, "status": "UP"})


if __name__ == "__main__":
    unittest.main()
