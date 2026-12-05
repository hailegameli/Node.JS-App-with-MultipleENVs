import os
from flask import Flask, request, jsonify
import mysql.connector

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

@app.route("/")
def home():
    return "Hello from Python Flask application!"

@app.route("/visits", methods=["GET"])
def get_visits():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM visits ORDER BY id DESC")
        records = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(records)

    except Exception as error:
        app.logger.exception("Database query failed")
        return jsonify({"error": "Database query failed"}), 500

@app.route("/visits", methods=["POST"])
def create_visit():
    try:
        data = request.get_json(silent=True) or {}
        message = data.get("message", "Hello from Python")

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO visits (application, message) VALUES (%s, %s)",
            ("Python", message)
        )

        connection.commit()
        record_id = cursor.lastrowid

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Record inserted successfully",
            "id": record_id
        }), 201

    except Exception:
        app.logger.exception("Database insert failed")
        return jsonify({"error": "Database insert failed"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
