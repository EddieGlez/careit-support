
import pytest

from unittest.mock import patch

from app import app


@pytest.fixture
def client():

    with app.test_client() as client:

        yield client


def test_analytics_page(client):

    response = client.get("/analytics")

    assert response.status_code == 200

    assert b"Operational Analytics" in response.data

    assert b"analytics.js" in response.data


def test_dashboard_required_elements(client):

    response = client.get("/analytics")

    required_elements = [

        b'id="analyticsKpis"',
        b'id="monthlyTicketsChart"',
        b'id="slaChart"',
        b'id="priorityChart"',
        b'id="applicationChart"',
        b'id="monthlySlaChart"',
        b'id="resolutionTimeChart"',
        b'id="backlogChart"',
        b'id="applicationPerformanceTable"',
        b'id="departmentPerformanceTable"',
        b'id="overdueTicketsTable"',
        b'id="heatmapContainer"',
        b'id="analyticsFilterForm"',
        b'id="generateInsightsButton"'

    ]

    for element in required_elements:

        assert element in response.data


def test_dashboard_datasets(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.get_json()

    required_datasets = {

        "summary",
        "sla",
        "applications",
        "departments",
        "monthly",
        "overdue",
        "priority",
        "matrix"

    }

    assert required_datasets.issubset(data.keys())


def test_ticket_status_totals(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    summary = response.get_json()["summary"]

    status_total = (

        summary["open_tickets"]

        + summary["in_progress_tickets"]

        + summary["completed_tickets"]

    )

    assert status_total == summary["total_tickets"]


def test_sla_classification_totals(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.get_json()

    sla = data["sla"]

    sla_total = (

        sla["sla_met"]

        + sla["sla_breached"]

        + sla["within_sla"]

        + sla["overdue_tickets"]

        + sla["unknown_sla"]

    )

    assert sla_total == (
        data["summary"]["total_tickets"]
    )


def test_heatmap_grand_total(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.get_json()

    total_tickets = data["summary"]["total_tickets"]

    if total_tickets == 0:

        assert data["matrix"] == []

        return

    total_rows = [

        row for row in data["matrix"]

        if row["department"] == "Total"

    ]

    assert len(total_rows) == 1

    assert total_rows[0]["Total"] == total_tickets


def test_overdue_queue_consistency(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert len(data["overdue"]) == (
        data["sla"]["overdue_tickets"]
    )

    for ticket in data["overdue"]:

        assert ticket["status"] in [
            "Open",
            "In Progress"
        ]

        assert ticket["hours_overdue"] >= 0


def test_dashboard_no_automatic_ai_request(client):

    with patch(
        "app.generate_operational_insights"
    ) as mock_ai:

        page_response = client.get("/analytics")

        data_response = client.get(
            "/api/analytics/dashboard"
        )

        assert page_response.status_code == 200

        assert data_response.status_code == 200

        mock_ai.assert_not_called()


def test_dashboard_database_failure(client):

    with patch(

        "app.get_prepared_dataset",

        side_effect=RuntimeError(
            "Simulated database failure"
        )

    ):

        response = client.get(
            "/api/analytics/dashboard"
        )

        assert response.status_code == 500

        assert response.is_json

        assert "error" in response.get_json()


def test_dashboard_cache_control(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    assert "no-store" in response.headers.get(
        "Cache-Control",
        ""
    )
