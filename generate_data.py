
import os
import random
from datetime import datetime, timedelta

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def connect_database():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


application_issues = {
    "Epic EMR": [
        "Unable to access patient orders",
        "Application running slowly",
        "Missing order information",
        "User authentication failure",
        "Documentation not saving"
    ],

    "Microsoft 365": [
        "Email synchronization failure",
        "Unable to open shared document",
        "Microsoft Teams connection issue",
        "Outlook application not responding"
    ],

    "Patient Portal": [
        "Unable to reset password",
        "Appointment information not displaying",
        "Login authentication error",
        "Notification delivery failure"
    ],

    "Laboratory Information System": [
        "Specimen tracking error",
        "Laboratory results not displaying",
        "Barcode scanning failure",
        "Order interface synchronization error"
    ],

    "Network Services": [
        "Intermittent network connection",
        "Unable to connect to Wi-Fi",
        "VPN authentication failure",
        "Network response time unusually slow"
    ]
}


def generate_ticket(applications, departments):

    application = random.choice(applications)
    department = random.choice(departments)

    title = random.choice(
        application_issues[application["name"]]
    )

    description = (
        f"{department['name']} reported an issue with "
        f"{application['name']}: {title}."
    )

    priority = random.choices(
        ["Low", "Medium", "High", "Critical"],
        weights=[25, 45, 25, 5],
        k=1
    )[0]

    status = random.choices(
        ["Open", "In Progress", "Resolved", "Closed"],
        weights=[20, 15, 45, 20],
        k=1
    )[0]

    now = datetime.now()

    created_at = now - timedelta(
        days=random.randint(4, 180),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59)
    )

    resolved_at = None
    resolution_notes = None
    updated_at = created_at

    if status in ["Resolved", "Closed"]:
        resolved_at = created_at + timedelta(
            hours=random.randint(1, 72)
        )

        resolution_notes = (
            "Issue investigated and resolved. "
            "Application functionality verified."
        )

        updated_at = resolved_at

    elif status == "In Progress":
        updated_at = created_at + timedelta(
            hours=random.randint(1, 24)
        )

    return (
        application["application_id"],
        department["department_id"],
        title,
        description,
        priority,
        status,
        resolution_notes,
        created_at,
        updated_at,
        resolved_at
    )


def populate_tickets(number_of_tickets=200):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        # Prevent accidental duplicate datasets
        cursor.execute(
            "SELECT COUNT(*) AS total FROM tickets"
        )

        existing_tickets = cursor.fetchone()["total"]

        if existing_tickets > 0:
            print(
                f"Database already contains "
                f"{existing_tickets} tickets."
            )
            print("Data generation cancelled.")
            return

        # Retrieve applications
        cursor.execute("SELECT * FROM applications")
        applications = cursor.fetchall()

        # Retrieve departments
        cursor.execute("SELECT * FROM departments")
        departments = cursor.fetchall()

        if not applications or not departments:
            print("Reference data is missing.")
            return

        # Generate fictional tickets
        tickets = []

        for _ in range(number_of_tickets):
            ticket = generate_ticket(
                applications, departments
            )
            tickets.append(ticket)

        # SQL insert statement
        query = """
            INSERT INTO tickets (
                application_id,
                department_id,
                title,
                description,
                priority,
                status,
                resolution_notes,
                created_at,
                updated_at,
                resolved_at
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
        """

        cursor.executemany(query, tickets)

        connection.commit()

        print(
            f"Successfully inserted "
            f"{cursor.rowcount} support tickets!"
        )

    except mysql.connector.Error as error:

        if connection is not None:
            connection.rollback()

        print(f"Database error: {error}")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    populate_tickets(200)

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM applications")
        applications = cursor.fetchall()

        print("Database connection successful!\n")

        for application in applications:
            print(application["name"])

    except mysql.connector.Error as error:
        print(f"Database error: {error}")

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
