
from database import connect_database


def get_reference_data():

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        # Retrieve supported applications
        cursor.execute("""
            SELECT application_id, name
            FROM applications
            ORDER BY name
        """)

        applications = cursor.fetchall()

        # Retrieve hospital departments
        cursor.execute("""
            SELECT department_id, name
            FROM departments
            ORDER BY name
        """)

        departments = cursor.fetchall()

        return {
            "applications": applications,
            "departments": departments
        }

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
