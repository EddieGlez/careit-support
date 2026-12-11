
from database import connect_database



def get_all_tickets(status=None, priority=None, search=None):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.ticket_id,
                t.title,
                t.description,
                a.name AS application,
                d.name AS department,
                t.priority,
                t.status,
                t.created_at,
                t.updated_at,
                t.resolved_at,
                t.resolution_notes
            FROM tickets t
            INNER JOIN applications a
                ON t.application_id = a.application_id
            INNER JOIN departments d
                ON t.department_id = d.department_id
            WHERE 1 = 1
        """

        parameters = []

        if status:
            query += " AND t.status = %s"
            parameters.append(status)

        if priority:
            query += " AND t.priority = %s"
            parameters.append(priority)

        if search:
            query += """
                AND (
                    t.title LIKE %s
                    OR t.description LIKE %s
                    OR a.name LIKE %s
                )
            """

            search_value = f"%{search}%"

            parameters.extend([
                search_value,
                search_value,
                search_value
            ])

        query += " ORDER BY t.created_at DESC"

        cursor.execute(query, tuple(parameters))

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()



def get_ticket_by_id(ticket_id):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.*,
                a.name AS application,
                d.name AS department
            FROM tickets t
            INNER JOIN applications a
                ON t.application_id = a.application_id
            INNER JOIN departments d
                ON t.department_id = d.department_id
            WHERE t.ticket_id = %s
        """

        cursor.execute(query, (ticket_id,))

        return cursor.fetchone()

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def create_ticket(data):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor()

        query = """
            INSERT INTO tickets (
                application_id,
                department_id,
                title,
                description,
                priority
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            data["application_id"],
            data["department_id"],
            data["title"],
            data["description"],
            data.get("priority", "Medium")
        )

        cursor.execute(query, values)

        ticket_id = cursor.lastrowid

        connection.commit()

        return ticket_id

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def update_ticket(ticket_id, data):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        # Check if the ticket exists
        cursor.execute(
            """
            SELECT ticket_id
            FROM tickets
            WHERE ticket_id = %s
            FOR UPDATE
            """,
            (ticket_id,)
        )

        ticket = cursor.fetchone()

        if ticket is None:
            connection.rollback()
            return False

        query = """
            UPDATE tickets
            SET
                priority = %s,
                status = %s,
                resolution_notes = %s,
                resolved_at = CASE
                    WHEN %s IN ('Resolved', 'Closed')
                    THEN COALESCE(
                        resolved_at,
                        CURRENT_TIMESTAMP
                    )
                    ELSE NULL
                END,
                updated_at = CURRENT_TIMESTAMP
            WHERE ticket_id = %s
        """

        values = (
            data["priority"],
            data["status"],
            data.get("resolution_notes"),
            data["status"],
            ticket_id
        )

        cursor.execute(query, values)

        connection.commit()

        return True

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def delete_ticket(ticket_id):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor()

        query = """
            DELETE FROM tickets
            WHERE ticket_id = %s
        """

        cursor.execute(query, (ticket_id,))

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def save_ai_analysis(ticket_id, analysis):

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor()

        recommendations = "\n".join(
            f"{index}. {step}"
            for index, step in enumerate(
                analysis["recommendations"], start=1
            )
        )

        formatted_analysis = (
            f"Priority reasoning:\n"
            f"{analysis['reasoning']}\n\n"
            f"Troubleshooting recommendations:\n"
            f"{recommendations}"
        )

        query = """
            UPDATE tickets
            SET
                ai_category = %s,
                ai_suggested_priority = %s,
                ai_recommendations = %s
            WHERE ticket_id = %s
        """

        values = (
            analysis["category"],
            analysis["suggested_priority"],
            formatted_analysis,
            ticket_id
        )

        cursor.execute(query, values)

        updated = cursor.rowcount > 0

        connection.commit()

        return updated

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
