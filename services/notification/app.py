from flask import Flask, request, jsonify
import mysql.connector
from config import Config

app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def serialize(row):
    if row and row.get("sent_at"):
        row["sent_at"] = row["sent_at"].isoformat()
    return row


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "notification", "status": "up"})


@app.route("/notifications", methods=["POST"])
def send_notification():
    data = request.get_json() or {}
    required = ["appointment_id", "patient_id", "channel", "type", "message"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    channel = str(data["channel"]).upper()
    if channel not in ("EMAIL", "SMS"):
        return jsonify({"error": "channel must be EMAIL or SMS"}), 400

    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """INSERT INTO notification_log
           (appointment_id, patient_id, channel, type, message)
           VALUES (%s, %s, %s, %s, %s)""",
        (data["appointment_id"], data["patient_id"], channel, data["type"], data["message"]),
    )
    conn.commit()
    new_id = cur.lastrowid
    cur.execute("SELECT * FROM notification_log WHERE notification_id = %s", (new_id,))
    row = serialize(cur.fetchone())
    cur.close()
    conn.close()
    print(f"[NOTIFY] {channel} -> patient#{row['patient_id']}: {row['message']}")
    return jsonify(row), 201


@app.route("/notifications", methods=["GET"])
def get_all():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM notification_log ORDER BY notification_id DESC")
    rows = [serialize(r) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/notifications/<int:nid>", methods=["GET"])
def get_one(nid):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM notification_log WHERE notification_id = %s", (nid,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        return jsonify({"error": "Not found"}), 404
    return jsonify(serialize(row))


@app.route("/notifications/patient/<int:pid>", methods=["GET"])
def get_for_patient(pid):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM notification_log WHERE patient_id = %s ORDER BY notification_id DESC",
        (pid,),
    )
    rows = [serialize(r) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(rows)


@app.route("/notifications/appointment/<int:aid>", methods=["GET"])
def get_for_appointment(aid):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM notification_log WHERE appointment_id = %s ORDER BY notification_id DESC",
        (aid,),
    )
    rows = [serialize(r) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(rows)


if __name__ == "__main__":
    app.run(port=Config.PORT, debug=Config.DEBUG)