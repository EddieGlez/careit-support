
import pytest
import mysql.connector

from unittest.mock import Mock


pytestmark = pytest.mark.integration


# ==============================
# SIMULATED DATABASE FAILURE
# ==============================

@pytest.fixture
def database_failure():

    return Mock(
        side_effect=mysql.connector.Error(
            "Simulated database connection failure"
        )
    )


# ==============================
# HEALTH ENDPOINT FAILURE
# ==============================

def test_health_database_unavailable(
    crud_client,
    database_failure,
    monkeypatch
):

    monkeypatch.setattr(
        "app.connect_database",
        database_failure
    )

    response = crud_client.get(
        "/api/health"
    )

    assert response.status_code == 503

    assert response.is_json

    data = response.get_json()

    assert data["status"] == "error"

    assert data["database"] == "disconnected"

    database_failure.assert_called_once()

    assert "Simulated database" not in (
        response.get_data(as_text=True)
    )


# ==============================
# APPLICATION PAGE FAILURES
# ==============================

@pytest.mark.parametrize(
    "path,service,expected_message",
    [
        (
            "/",
            "get_dashboard_stats",
            "Unable to load dashboard"
        ),
        (
            "/tickets",
            "get_all_tickets",
            "Unable to load tickets"
        ),
        (
            "/tickets/new",
            "get_reference_data",
            "Unable to load ticket form"
        ),
        (
            "/tickets/1",
            "get_ticket_by_id",
            "Unable to load ticket details"
        )
    ]
)
def test_application_page_database_failure(
    crud_client,
    database_failure,
    monkeypatch,
    path,
    service,
    expected_message
):

    monkeypatch.setattr(
        f"app.{service}",
        database_failure
    )

    response = crud_client.get(path)

    assert response.status_code == 500

    page_content = response.get_data(
        as_text=True
    )

    assert expected_message in page_content

    assert "Simulated database" not in (
        page_content
    )

    database_failure.assert_called_once()

# ==============================
# TICKET RETRIEVAL FAILURES
# ==============================

@pytest.mark.parametrize(
    "path,service,expected_error",
    [
        (
            "/api/tickets",
            "get_all_tickets",
            "Unable to retrieve tickets"
        ),
        (
            "/api/tickets/1",
            "get_ticket_by_id",
            "Unable to retrieve ticket"
        )
    ]
)
def test_ticket_retrieval_database_failure(
    crud_client,
    database_failure,
    monkeypatch,
    path,
    service,
    expected_error
):

    monkeypatch.setattr(
        f"app.{service}",
        database_failure
    )

    response = crud_client.get(path)

    assert response.status_code == 500

    assert response.is_json

    assert response.get_json()["error"] == (
        expected_error
    )

    database_failure.assert_called_once()


# ==============================
# TICKET CREATION FAILURE
# ==============================

def test_create_ticket_database_failure(
    crud_client,
    test_ticket_payload,
    database_failure,
    monkeypatch
):

    monkeypatch.setattr(
        "app.create_ticket",
        database_failure
    )

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 500

    assert response.get_json()["error"] == (
        "Unable to create ticket"
    )

    database_failure.assert_called_once()


# ==============================
# TICKET UPDATE FAILURE
# ==============================

def test_update_ticket_database_failure(
    crud_client,
    database_failure,
    monkeypatch
):

    monkeypatch.setattr(
        "app.update_ticket",
        database_failure
    )

    response = crud_client.put(
        "/api/tickets/1",
        json={
            "priority": "High",
            "status": "In Progress",
            "resolution_notes": "QA test"
        }
    )

    assert response.status_code == 500

    assert response.get_json()["error"] == (
        "Unable to update ticket"
    )

    database_failure.assert_called_once()

# ==============================
# TICKET DELETION FAILURE
# ==============================

def test_delete_ticket_database_failure(
    crud_client,
    database_failure,
    monkeypatch
):

    monkeypatch.setattr(
        "app.delete_ticket",
        database_failure
    )

    response = crud_client.delete(
        "/api/tickets/1"
    )

    assert response.status_code == 500

    assert response.get_json()["error"] == (
        "Unable to delete ticket"
    )

    database_failure.assert_called_once()


# ==============================
# REPORT GENERATION FAILURE
# ==============================

def test_csv_report_database_failure(
    crud_client,
    database_failure,
    monkeypatch
):

    monkeypatch.setattr(
        "app.generate_report_csv",
        database_failure
    )

    response = crud_client.get(
        "/api/reports/operational_summary/csv"
    )

    assert response.status_code == 500

    assert response.is_json

    assert response.get_json()["error"] == (
        "Unable to retrieve report data"
    )

    database_failure.assert_called_once()
