
from database import connect_database


def get_dashboard_stats():

    connection = None
    cursor = None

    try:

        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                COUNT(*) AS total_tickets,

                COUNT(
                    CASE WHEN status = 'Open'
                    THEN 1 END
                ) AS open_tickets,

                COUNT(
                    CASE WHEN status = 'In Progress'
                    THEN 1 END
                ) AS in_progress_tickets,

                COUNT(
                    CASE WHEN status IN ('Resolved', 'Closed')
                    THEN 1 END
                ) AS completed_tickets

            FROM tickets
        """

        cursor.execute(query)

        return cursor.fetchone()

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
