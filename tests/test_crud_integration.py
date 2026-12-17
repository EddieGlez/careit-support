
import pytest

from database import connect_database


pytestmark = pytest.mark.integration


# ==============================
# DATABASE VERIFICATION HELPERS
# ==============================

def fetch_ticket_by_title(title):

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT *
                FROM tickets
                WHERE title = %s
                """,
                (title,)
            )

            return cursor.fetchone()

        finally:
            cursor.close()

    finally:
        connection.close()


def fetch_ticket_by_id(ticket_id):

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT *
                FROM tickets
                WHERE ticket_id = %s
                """,
                (ticket_id,)
            )

            return cursor.fetchone()

        finally:
            cursor.close()

    finally:
        connection.close()


# ==============================
# DATABASE ISOLATION TEST
# ==============================

def test_database_isolation(
    isolated_test_database
):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT DATABASE(), CURRENT_USER()"
            )

            database_name, database_user = cursor.fetchone()

            assert database_name == "careit_support_test"

            assert database_user.startswith(
                "careit_test_user@"
            )

        finally:
            cursor.close()

    finally:
        connection.close()


# ==============================
# CREATED TICKET FIXTURE
# ==============================

@pytest.fixture
def created_ticket(
    crud_client,
    test_ticket_payload
):

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 201, (
        response.get_data(as_text=True)
    )

    ticket = fetch_ticket_by_title(
        test_ticket_payload["title"]
    )

    assert ticket is not None

    return ticket


# ==============================
# CREATE TESTS
# ==============================

def test_create_ticket(
    crud_client,
    test_ticket_payload
):

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 201, (
        response.get_data(as_text=True)
    )

    ticket = fetch_ticket_by_title(
        test_ticket_payload["title"]
    )

    assert ticket is not None

    assert ticket["ticket_id"] > 0

    assert ticket["title"] == (
        test_ticket_payload["title"]
    )

    assert ticket["description"] == (
        test_ticket_payload["description"]
    )

    assert ticket["application_id"] == (
        test_ticket_payload["application_id"]
    )

    assert ticket["department_id"] == (
        test_ticket_payload["department_id"]
    )

    assert ticket["priority"] == "Medium"

    assert ticket["status"] == "Open"

    assert ticket["created_at"] is not None

    assert ticket["resolved_at"] is None


def test_new_ticket_default_ai_fields(
    created_ticket
):

    assert created_ticket["ai_category"] is None

    assert created_ticket[
        "ai_suggested_priority"
    ] is None

    assert created_ticket[
        "ai_recommendations"
    ] is None


# ==============================
# READ TESTS
# ==============================

def test_get_ticket(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    response = crud_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert response.status_code == 200

    assert response.is_json

    data = response.get_json()

    if isinstance(data, dict) and "ticket" in data:

        data = data["ticket"]

    assert data["ticket_id"] == ticket_id

    assert data["title"] == (
        created_ticket["title"]
    )

    assert data["status"] == "Open"


def test_list_tickets(
    crud_client,
    created_ticket
):

    response = crud_client.get(
        "/api/tickets"
    )

    assert response.status_code == 200

    assert response.is_json

    data = response.get_json()

    if isinstance(data, dict):

        data = data["tickets"]

    assert isinstance(data, list)

    assert any(

        ticket["ticket_id"]
        == created_ticket["ticket_id"]

        for ticket in data

    )


def test_get_nonexistent_ticket(crud_client):

    response = crud_client.get(
        "/api/tickets/2147483647"
    )

    assert response.status_code == 404



# ==============================
# UPDATE TESTS
# ==============================

def test_update_ticket_priority(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Open",
            "resolution_notes": ""
        }
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    updated = fetch_ticket_by_id(ticket_id)

    assert updated["priority"] == "High"

    assert updated["status"] == "Open"

    assert updated["title"] == (
        created_ticket["title"]
    )


def test_update_ticket_status(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    notes = "Investigating the reported issue."

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": "In Progress",
            "resolution_notes": notes
        }
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    updated = fetch_ticket_by_id(ticket_id)

    assert updated["status"] == "In Progress"

    assert updated["resolution_notes"] == notes

    assert updated["resolved_at"] is None


def test_resolve_ticket(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    notes = (
        "Corrected application configuration "
        "and verified normal operation."
    )

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": "Resolved",
            "resolution_notes": notes
        }
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    updated = fetch_ticket_by_id(ticket_id)

    assert updated["status"] == "Resolved"

    assert updated["resolution_notes"] == notes

    assert updated["resolved_at"] is not None

    assert updated["resolved_at"] >= (
        updated["created_at"]
    )


def test_close_ticket(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": "Closed",
            "resolution_notes":
                "Issue resolved and verified."
        }
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    updated = fetch_ticket_by_id(ticket_id)

    assert updated["status"] == "Closed"

    assert updated["resolved_at"] is not None


# ==============================
# DELETE TESTS
# ==============================

def test_delete_ticket(
    crud_client,
    created_ticket
):

    ticket_id = created_ticket["ticket_id"]

    response = crud_client.delete(
        f"/api/tickets/{ticket_id}"
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    deleted = fetch_ticket_by_id(ticket_id)

    assert deleted is None

    get_response = crud_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert get_response.status_code == 404


def test_delete_nonexistent_ticket(
    crud_client
):

    response = crud_client.delete(
        "/api/tickets/2147483647"
    )

    assert response.status_code == 404


# ==============================
# COMPLETE INCIDENT LIFECYCLE
# ==============================

def test_complete_ticket_lifecycle(
    crud_client,
    test_ticket_payload
):

    # 1. Create incident

    create_response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert create_response.status_code == 201

    ticket = fetch_ticket_by_title(
        test_ticket_payload["title"]
    )

    assert ticket is not None

    ticket_id = ticket["ticket_id"]

    assert ticket["status"] == "Open"


    # 2. Retrieve incident

    get_response = crud_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert get_response.status_code == 200


    # 3. Begin investigation

    progress_response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "In Progress",
            "resolution_notes":
                "Investigation started."
        }
    )

    assert progress_response.status_code == 200

    ticket = fetch_ticket_by_id(ticket_id)

    assert ticket["status"] == "In Progress"

    assert ticket["priority"] == "High"

    assert ticket["resolved_at"] is None


    # 4. Resolve incident

    resolve_response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Resolved",
            "resolution_notes":
                "Issue corrected and verified."
        }
    )

    assert resolve_response.status_code == 200

    ticket = fetch_ticket_by_id(ticket_id)

    assert ticket["status"] == "Resolved"

    assert ticket["resolved_at"] is not None

    resolved_at = ticket["resolved_at"]


    # 5. Close incident

    close_response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Closed",
            "resolution_notes":
                "Resolution verified and ticket closed."
        }
    )

    assert close_response.status_code == 200

    ticket = fetch_ticket_by_id(ticket_id)

    assert ticket["status"] == "Closed"

    assert ticket["resolved_at"] == resolved_at


    # 6. Delete incident

    delete_response = crud_client.delete(
        f"/api/tickets/{ticket_id}"
    )

    assert delete_response.status_code == 200

    assert fetch_ticket_by_id(ticket_id) is None


    # 7. Verify deleted incident is inaccessible

    final_response = crud_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert final_response.status_code == 404
