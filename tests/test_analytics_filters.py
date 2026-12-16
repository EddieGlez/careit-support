
import pytest

from app import app


@pytest.fixture
def client():

    with app.test_client() as client:

        yield client


def test_filter_options(client):

    response = client.get(
        "/api/analytics/filters"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "applications" in data
    assert "departments" in data
    assert "Critical" in data["priorities"]
    assert "Open" in data["statuses"]


@pytest.mark.parametrize("priority", [

    "Critical",
    "High",
    "Medium",
    "Low"

])
def test_priority_filter(client, priority):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={
            "priority": priority
        }

    )

    assert response.status_code == 200

    data = response.get_json()

    total = data["summary"]["total_tickets"]

    distribution = {

        item["priority"]: item["total_tickets"]

        for item in data["priority"]

    }

    assert distribution[priority] == total

    assert all(

        count == 0

        for name, count in distribution.items()

        if name != priority

    )

    assert all(

        ticket["priority"] == priority

        for ticket in data["overdue"]

    )


def test_resolved_status_filter(client):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={
            "status": "Resolved"
        }

    )

    assert response.status_code == 200

    data = response.get_json()

    summary = data["summary"]

    assert summary["open_tickets"] == 0

    assert summary["in_progress_tickets"] == 0

    assert summary["total_tickets"] == (
        summary["completed_tickets"]
    )

    assert data["sla"]["overdue_tickets"] == 0


def test_combined_filters(client):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={

            "priority": "Critical",

            "status": "Open"

        }

    )

    assert response.status_code == 200

    data = response.get_json()

    summary = data["summary"]

    assert summary["total_tickets"] == (
        summary["critical_tickets"]
    )

    assert summary["total_tickets"] == (
        summary["open_tickets"]
    )


@pytest.mark.parametrize("parameter,value", [

    ("date_range", "invalid"),

    ("priority", "Urgent"),

    ("status", "Invalid")

])
def test_invalid_filters(client, parameter, value):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={
            parameter: value
        }

    )

    assert response.status_code == 400


def test_empty_filter_results(client):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={

            "application":
                "__nonexistent_test_application__"

        }

    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["summary"]["total_tickets"] == 0

    assert data["applications"] == []

    assert data["departments"] == []

    assert data["monthly"] == []

    assert data["overdue"] == []

    assert data["matrix"] == []

    assert data["sla"]["sla_compliance_rate"] is None


def test_filtered_totals_match(client):

    response = client.get(

        "/api/analytics/dashboard",

        query_string={
            "date_range": "90"
        }

    )

    assert response.status_code == 200

    data = response.get_json()

    total = data["summary"]["total_tickets"]

    assert sum(

        item["total_tickets"]

        for item in data["applications"]

    ) == total

    assert sum(

        item["total_tickets"]

        for item in data["departments"]

    ) == total

    assert sum(

        item["total_tickets"]

        for item in data["priority"]

    ) == total

    assert len(data["overdue"]) == (
        data["sla"]["overdue_tickets"]
    )
