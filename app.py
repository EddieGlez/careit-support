
from flask import Flask, jsonify
import mysql.connector

from database import connect_database

app = Flask(__name__)


@app.route("/")
def home():
    return "Welcome to CareIT Support!"


@app.route("/api/health")
def health_check():

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT COUNT(*) AS total FROM tickets"
        )

        result = cursor.fetchone()

        return jsonify({
            "application": "CareIT Support",
            "status": "online",
            "database": "connected",
            "total_tickets": result["total"]
        })

    except mysql.connector.Error:
        app.logger.exception("Database health check failed")

        return jsonify({
            "application": "CareIT Support",
            "status": "error",
            "database": "disconnected"
        }), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    app.run(debug=True, port=5001)
