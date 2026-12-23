# MediBook-18 — final Phase 3

Public repository: https://github.com/0MohamedAshraf/MediBook-18

MediBook-18 is Team 18's clinic appointment system. The five Flask services share the `clinic_system` MySQL database. The browser uses JSP pages and servlets; servlets call the services over HTTP. The team clinic name is **MediBook-18**, the booking fee is **38.00 EGP**, and the loyalty discount starts after **3 completed visits**.

## Docker Compose (quick start)

With Docker Desktop running, run `docker compose up` from the repository root. Open `http://localhost:8081/medibook-18/`. MySQL is available on `localhost:3306` (user `root`, password `medibook`), and the five API services are available on `localhost:5001` through `localhost:5005` in the order listed below. The schema and sample data load automatically into a persistent Docker volume on the first start. Run `docker compose down` to stop the stack.

## Requirements and startup

- Python 3.8+ with the packages in each `services/*/requirements.txt`.
- MySQL 8 or compatible, Java 17, Maven, and a Servlet 6 container such as Tomcat 10.1.

1. Create a MySQL account with access to `clinic_system`, or use a local account and set `CLINIC_DB_USER` and `CLINIC_DB_PASSWORD`. Optionally set `CLINIC_DB_HOST` and `CLINIC_DB_PORT`. Run `database/schema.sql` followed by `database/sample_data.sql` **once**. The schema creates the database.
2. Install each service's requirements and start each `app.py` in its own terminal. Ports: Appointment **5001**, Doctor **5002**, Billing **5003**, Patient **5004**, Notification **5005**. Each service has `/health`. The services use `APPOINTMENT_SERVICE_URL`, `DOCTOR_SERVICE_URL`, `BILLING_SERVICE_URL`, `PATIENT_SERVICE_URL`, and `NOTIFICATION_SERVICE_URL` when set; otherwise they use localhost and these ports.
3. Run `mvn -f webapp/pom.xml package`. Deploy `webapp/target/medibook-18.war` to Tomcat and open `http://localhost:8080/medibook-18/`.
4. Register or log in. Choose a doctor and free slot, review the quote, enter a reason, and confirm. Visit **My appointments** to cancel or reschedule a confirmed booking. Visit **Doctor dashboard** to pick a doctor/date and mark a confirmed visit completed.

The sample slots are dated **27–28 December 2026**. Adjust `database/sample_data.sql` before importing when demonstrating on a later date. If you reseed, recreate the database first or use a fresh MySQL instance.

## Workflow and service failures

- Booking reserves a slot, saves a confirmed appointment, creates an invoice, then sends email and SMS through the Notification Service. If invoice creation fails, the Appointment Service cancels the appointment, releases the slot, and returns 503. If notification fails, booking succeeds with `"notification":"FAILED"`.
- Cancellation changes the appointment to `CANCELLED`, releases the slot for another booking, cancels its invoice, and sends a cancellation notification. The notification is best effort.
- Completion changes a confirmed appointment to `COMPLETED`, increments the patient's completed visits, then sends a completion notification. Repeat completion returns 409, so a normal retry cannot count a visit twice.
- The patient appointments endpoint combines the profile and the patient's appointment list. The doctor dashboard endpoint filters a doctor's appointments by slot date and includes patient names.
- Rescheduling accepts a **different available slot for the same doctor**. It reserves the new slot, releases the old slot, updates the appointment, and sends a reschedule notification. The invoice stays unchanged.
- All Flask services return JSON errors as `{"error":{"code":"...","message":"..."}}`. A missing dependency gives a clean 503. The JSP app forwards service errors to `error.jsp`; a refused connection displays “This service is temporarily unavailable, please try again”.

## Checks and demo sequence

Run `python -m unittest discover -s tests -v` for the focused workflow and failure tests. With a fresh seeded database and all services running, `python tests/live_smoke.py` checks the API journey. With Tomcat deployed, `python tests/browser_smoke.py` checks the JSP/Servlet journey; set `MEDIBOOK_WEB_URL` if Tomcat is on a port other than 8080. Both smoke scripts create test records. Import `postman/medibook-18.postman_collection.json` for each endpoint and error examples. Set the collection variables `patient_id`, `slot_id`, `appointment_id`, `new_slot_id`, and `appointment_date` to records in your database. Some mutation requests change the same appointment, so run them with fresh bookings when demonstrating distinct flows.

For the live demonstration, keep MySQL, all five services, and Tomcat running. Book an available slot and check the invoice and two notification rows in MySQL plus the console messages. Cancel it and show that the slot can be booked again. Book another appointment, complete it from the dashboard, and show the patient's incremented visit count. Book one more appointment and reschedule it to another free slot of the same doctor. Finally, stop one service and show a 503 response, then restart it.

## Team work split

Student IDs are pending confirmation from the team; replace the placeholders before the final submission. Each student should review, explain, and push their own assigned changes for the individual discussion.

| Student | ID | Ownership for final discussion |
| --- | --- | --- |
| Mohamed Kotb | 20230315 | Billing quote, invoices, invoice cancellation, loyalty and insurance rules |
| Youssef Hossam | 20230490 | Appointment booking, cancellation, completion, compensation and 503 behavior |
| Abdulrahman Elgamal | 20230213 | Notification Service, message/log behavior, Patient appointments endpoint |
| Mario Dawod | 20230304 | JSP and servlet flow: booking, My appointments, error page, doctor dashboard, reschedule UI |
| Mohamed Ashraf | 20230320 | Doctor Service slots, reschedule integration, database, Postman, README, end-to-end demo and submission |

