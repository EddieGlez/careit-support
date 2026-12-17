
import pytest

from database import connect_database
from reference_service import get_reference_data
from analytics import get_dashboard_stats


pytestmark = pytest.mark.integration



# ==============================
# REFERENCE SERVICE TESTS
# ==============================

def test_reference_data_structure(
    isolated_test_database
):

    data = get_reference_data()

    assert isinstance(data, dict)

    assert "applications" in data

    assert "departments" in data

    assert isinstance(data["applications"], list)

    assert isinstance(data["departments"], list)


def test_reference_applications(
    isolated_test_database
):

    data = get_reference_data()

    applications = data["applications"]

    assert len(applications) > 0

    for application in applications:

        assert application["application_id"] > 0

        assert isinstance(application["name"], str)

        assert application["name"].strip()


def test_reference_departments(
    isolated_test_database
):

    data = get_reference_data()

    departments = data["departments"]

    assert len(departments) > 0

    for department in departments:

        assert department["department_id"] > 0

        assert isinstance(department["name"], str)

        assert department["name"].strip()


def test_reference_ids_are_unique(
    isolated_test_database
):

    data = get_reference_data()

    application_ids = [
        item["application_id"]
        for item in data["applications"]
    ]

    department_ids = [
        item["department_id"]
        for item in data["departments"]
    ]

    assert len(application_ids) == len(
        set(application_ids)
    )

    assert len(department_ids) == len(
        set(department_ids)
    )


# ==============================
# HEALTH ENDPOINT TESTS
# ==============================

def test_application_health(crud_client):

    response = crud_client.get(
        "/api/health"
    )

    assert response.status_code == 200

    assert response.is_json

    data = response.get_json()

    assert data["application"] == "CareIT Support"

    assert data["status"] == "online"

    assert data["database"] == "connected"

    assert isinstance(data["total_tickets"], int)

    assert data["total_tickets"] >= 0


def test_health_ticket_count_matches_database(
    crud_client
):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT COUNT(*) FROM tickets"
            )

            expected_count = cursor.fetchone()[0]

        finally:
            cursor.close()

    finally:
        connection.close()

    response = crud_client.get(
        "/api/health"
    )

    assert response.status_code == 200

    assert response.get_json()[
        "total_tickets"
    ] == expected_count


# ==============================
# APPLICATION PAGE TESTS
# ==============================

@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/tickets",
        "/tickets/new",
        "/analytics",
        "/reports"
    ]
)
def test_application_pages_load(
    crud_client,
    path
):

    response = crud_client.get(path)

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    assert response.mimetype == "text/html"

    assert len(response.data) > 0


def test_new_ticket_page_reference_data(
    crud_client
):

    reference_data = get_reference_data()

    response = crud_client.get(
        "/tickets/new"
    )

    assert response.status_code == 200

    page_html = response.get_data(as_text=True)

    from html import unescape

    page_text = unescape(page_html)

    for application in reference_data["applications"]:

        assert application["name"] in page_text

    for department in reference_data["departments"]:

        assert department["name"] in page_text


def test_nonexistent_ticket_details_page(
    crud_client
):

    response = crud_client.get(
        "/tickets/2147483647"
    )

    assert response.status_code == 404


def test_nonexistent_application_page(
    crud_client
):

    response = crud_client.get(
        "/nonexistent-page"
    )

    assert response.status_code == 404


# ==============================
# DASHBOARD STATISTICS TESTS
# ==============================

def test_dashboard_statistics_structure(
    isolated_test_database
):

    stats = get_dashboard_stats()

    assert isinstance(stats, dict)

    assert len(stats) > 0


def test_dashboard_statistics_with_new_ticket(
    crud_client,
    test_ticket_payload
):

    initial_stats = get_dashboard_stats()

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 201

    updated_stats = get_dashboard_stats()

    assert isinstance(updated_stats, dict)

    assert updated_stats.keys() == initial_stats.keys()

    assert updated_stats != initial_stats


def test_dashboard_statistics_empty_database(
    isolated_test_database
):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT COUNT(*) FROM tickets"
            )

            ticket_count = cursor.fetchone()[0]

        finally:
            cursor.close()

    finally:
        connection.close()

    assert ticket_count == 0, (
        "Test database must be empty before this test."
    )

    stats = get_dashboard_stats()

    assert isinstance(stats, dict)

    assert len(stats) > 0
