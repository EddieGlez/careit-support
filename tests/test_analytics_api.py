
import csv
import io

import pytest

from app import app


@pytest.fixture
def client():

    app.config["TESTING"] = True

    with app.test_client() as client:

        yield client


@pytest.mark.parametrize("section", [

    "summary",
    "sla",
    "applications",
    "departments",
    "monthly",
    "overdue",
    "priority",
    "matrix",
    "dashboard"

])
def test_analytics_endpoints(client, section):

    response = client.get(
        f"/api/analytics/{section}"
    )

    assert response.status_code == 200

    assert response.is_json

    assert response.get_json() is not None


def test_invalid_analytics_section(client):

    response = client.get(
        "/api/analytics/invalid"
    )

    assert response.status_code == 404


@pytest.mark.parametrize("report_name", [

    "operational_summary",
    "sla_summary",
    "application_performance",
    "department_performance",
    "monthly_trends",
    "overdue_tickets",
    "incident_matrix",
    "priority_distribution"

])
def test_csv_downloads(client, report_name):

    response = client.get(
        f"/api/reports/{report_name}/csv"
    )

    assert response.status_code == 200

    assert response.mimetype == "text/csv"

    assert "attachment" in response.headers[
        "Content-Disposition"
    ]

    assert f"{report_name}.csv" in response.headers[
        "Content-Disposition"
    ]

    content = response.data.decode("utf-8-sig")

    rows = list(
        csv.reader(io.StringIO(content))
    )

    assert len(rows) >= 1

    assert len(rows[0]) >= 2


def test_invalid_csv_report(client):

    response = client.get(
        "/api/reports/invalid/csv"
    )

    assert response.status_code == 404


def test_reports_page(client):

    response = client.get("/reports")

    assert response.status_code == 200

    assert b"Reports &amp; Exports" in response.data


def test_dashboard_totals(client):

    response = client.get(
        "/api/analytics/dashboard"
    )

    assert response.status_code == 200

    data = response.get_json()

    total_tickets = data["summary"]["total_tickets"]

    assert sum(
        item["total_tickets"]
        for item in data["applications"]
    ) == total_tickets

    assert sum(
        item["total_tickets"]
        for item in data["departments"]
    ) == total_tickets

    assert sum(
        item["total_tickets"]
        for item in data["priority"]
    ) == total_tickets

    assert len(
        data["overdue"]
    ) == data["sla"]["overdue_tickets"]
