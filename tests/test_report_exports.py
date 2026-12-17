
import csv
import io
import pytest
import pandas as pd

from report_service import (
    generate_reports,
    generate_report_csv,
    export_all_reports
)


pytestmark = pytest.mark.integration


# ==============================
# EXPECTED REPORTS
# ==============================

EXPECTED_REPORTS = [
    "operational_summary",
    "sla_summary",
    "application_performance",
    "department_performance",
    "monthly_trends",
    "overdue_tickets",
    "incident_matrix",
    "priority_distribution"
]


# ==============================
# REPORT TEST DATA
# ==============================

@pytest.fixture
def report_test_ticket(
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

    return response.get_json()["ticket_id"]


# ==============================
# REPORT GENERATION TESTS
# ==============================

def test_generate_all_reports(
    report_test_ticket
):

    reports = generate_reports()

    assert isinstance(reports, dict)

    assert set(reports.keys()) == set(
        EXPECTED_REPORTS
    )

    for name, dataframe in reports.items():

        assert isinstance(
            dataframe,
            pd.DataFrame
        ), f"{name} is not a DataFrame"

        assert len(dataframe.columns) > 0


def test_generate_reports_empty_database(
    isolated_test_database
):

    reports = generate_reports()

    assert isinstance(reports, dict)

    assert set(reports.keys()) == set(
        EXPECTED_REPORTS
    )

    for dataframe in reports.values():

        assert isinstance(
            dataframe,
            pd.DataFrame
        )

# ==============================
# INDIVIDUAL CSV GENERATION
# ==============================

@pytest.mark.parametrize(
    "report_name",
    EXPECTED_REPORTS
)
def test_generate_individual_csv(
    report_test_ticket,
    report_name
):

    csv_content = generate_report_csv(
        report_name
    )

    assert isinstance(csv_content, str)

    assert len(csv_content) > 0

    csv_content = csv_content.lstrip("\ufeff")

    reader = csv.reader(
        io.StringIO(csv_content)
    )

    rows = list(reader)

    assert len(rows) >= 1

    headers = rows[0]

    assert len(headers) > 0

    for row in rows[1:]:

        assert len(row) == len(headers)


# ==============================
# CSV DOWNLOAD ENDPOINTS
# ==============================

@pytest.mark.parametrize(
    "report_name",
    EXPECTED_REPORTS
)
def test_csv_download_headers(
    crud_client,
    report_test_ticket,
    report_name
):

    response = crud_client.get(
        f"/api/reports/{report_name}/csv"
    )

    assert response.status_code == 200

    assert response.mimetype == "text/csv"

    assert "attachment" in (
        response.headers["Content-Disposition"]
    )

    assert f"{report_name}.csv" in (
        response.headers["Content-Disposition"]
    )

    assert response.headers.get(
        "Cache-Control"
    ) == "no-store"

    assert response.headers.get(
        "X-Content-Type-Options"
    ) == "nosniff"

    assert len(response.data) > 0



# ==============================
# INVALID REPORT REQUESTS
# ==============================

@pytest.mark.parametrize(
    "report_name",
    [
        "unknown",
        "invalid_report",
        "nonexistent_report"
    ]
)
def test_invalid_report_download(
    crud_client,
    report_name
):

    response = crud_client.get(
        f"/api/reports/{report_name}/csv"
    )

    assert response.status_code == 404

    assert response.is_json

    assert "error" in response.get_json()



# ==============================
# FILE EXPORT TESTS
# ==============================

def test_export_all_reports(
    report_test_ticket,
    tmp_path,
    monkeypatch
):

    # Redirect exports to a temporary directory

    monkeypatch.setattr(
        "report_service.EXPORT_DIR",
        tmp_path
    )

    # Generate all report files

    exported_files = export_all_reports()

    assert len(exported_files) == len(
        EXPECTED_REPORTS
    )

    # Verify files exist in the temporary directory

    csv_files = list(
        tmp_path.rglob("*.csv")
    )

    assert len(csv_files) == len(
        EXPECTED_REPORTS
    )

    assert set(exported_files) == set(csv_files)

    # Verify filenames

    actual_filenames = {
        file.name
        for file in csv_files
    }

    expected_filenames = {
        f"{name}.csv"
        for name in EXPECTED_REPORTS
    }

    assert actual_filenames == expected_filenames

    # Verify CSV file contents

    for file in csv_files:

        assert file.is_file()

        assert file.stat().st_size > 0

        assert file.is_relative_to(tmp_path)

        assert file.read_bytes().startswith(
            b"\xef\xbb\xbf"
        )

        dataframe = pd.read_csv(
            file,
            encoding="utf-8-sig"
        )

        assert isinstance(
            dataframe,
            pd.DataFrame
        )

        assert len(dataframe.columns) > 0

