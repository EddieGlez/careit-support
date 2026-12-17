
import pandas as pd
import pytest

from data_analysis import (
    prepare_ticket_data,
    filter_ticket_data,
    calculate_performance_metrics,
    calculate_sla_compliance,
    calculate_sla_metrics,
    get_overdue_tickets,
    analyze_application_performance,
    analyze_department_performance,
    analyze_application_department_matrix,
    analyze_priority_distribution,
    analyze_monthly_trends
)


pytestmark = pytest.mark.unit


@pytest.fixture
def prepared_tickets(sample_ticket_data):

    df = prepare_ticket_data(
        sample_ticket_data
    )

    return calculate_sla_compliance(df)



def test_prepare_ticket_data(sample_ticket_data):

    df = prepare_ticket_data(
        sample_ticket_data
    )

    assert len(df) == 5

    assert pd.api.types.is_datetime64_any_dtype(
        df["created_at"]
    )

    assert "is_completed" in df.columns

    assert "resolution_hours" in df.columns

    assert "created_month" in df.columns

    assert "resolved_month" in df.columns

    assert "ai_analyzed" in df.columns

    assert df["is_completed"].sum() == 3


def test_resolution_hours(prepared_tickets):

    tickets = prepared_tickets.set_index(
        "ticket_id"
    )

    assert tickets.loc[1, "resolution_hours"] == 2

    assert tickets.loc[2, "resolution_hours"] == 30

    assert tickets.loc[5, "resolution_hours"] == 10

    assert pd.isna(
        tickets.loc[3, "resolution_hours"]
    )


def test_prepare_does_not_modify_input(
    sample_ticket_data
):

    original_columns = list(
        sample_ticket_data.columns
    )

    prepare_ticket_data(sample_ticket_data)

    assert list(
        sample_ticket_data.columns
    ) == original_columns


def test_operational_metrics(prepared_tickets):

    metrics = calculate_performance_metrics(
        prepared_tickets
    )

    assert metrics["total_tickets"] == 5

    assert metrics["open_tickets"] == 1

    assert metrics["in_progress_tickets"] == 1

    assert metrics["completed_tickets"] == 3

    assert metrics["critical_tickets"] == 2

    assert metrics["resolution_rate"] == 60.0

    assert metrics["average_resolution_hours"] == 14.0

    assert metrics["ai_analyzed_tickets"] == 2

    assert metrics["ai_adoption_rate"] == 40.0


@pytest.mark.parametrize(
    "ticket_id,expected_status",
    [
        (1, "Met"),
        (2, "Breached"),
        (3, "Overdue"),
        (4, "Within SLA"),
        (5, "Met")
    ]
)
def test_sla_classification(
    prepared_tickets,
    ticket_id,
    expected_status
):

    ticket = prepared_tickets.loc[
        prepared_tickets["ticket_id"] == ticket_id
    ].iloc[0]

    assert ticket["sla_status"] == expected_status


def test_sla_metrics(prepared_tickets):

    metrics = calculate_sla_metrics(
        prepared_tickets
    )

    assert metrics["sla_met"] == 2

    assert metrics["sla_breached"] == 1

    assert metrics["within_sla"] == 1

    assert metrics["overdue_tickets"] == 1

    assert metrics["unknown_sla"] == 0

    assert metrics["evaluated_tickets"] == 3

    assert metrics["sla_compliance_rate"] == 66.67


@pytest.mark.parametrize(
    "resolution_hours,expected_status",
    [
        (3.99, "Met"),
        (4.00, "Met"),
        (4.01, "Breached")
    ]
)
def test_sla_boundary(
    sample_ticket_data,
    resolution_hours,
    expected_status
):

    df = sample_ticket_data.iloc[[0]].copy()

    created_at = (
        pd.Timestamp.now()
        - pd.Timedelta(days=2)
    )

    df["created_at"] = created_at

    df["resolved_at"] = (
        created_at
        + pd.Timedelta(hours=resolution_hours)
    )

    df["updated_at"] = df["resolved_at"]

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == (
        expected_status
    )


def test_negative_resolution_time(
    sample_ticket_data
):

    df = sample_ticket_data.iloc[[0]].copy()

    df["resolved_at"] = (
        df["created_at"]
        - pd.Timedelta(hours=1)
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert pd.isna(
        df.iloc[0]["resolution_hours"]
    )

    assert df.iloc[0]["sla_status"] == "Unknown"


def test_missing_resolution_timestamp(
    sample_ticket_data
):

    df = sample_ticket_data.iloc[[0]].copy()

    df["resolved_at"] = None

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert pd.isna(
        df.iloc[0]["resolution_hours"]
    )

    assert df.iloc[0]["sla_status"] == "Unknown"


def test_overdue_tickets(prepared_tickets):

    overdue = get_overdue_tickets(
        prepared_tickets
    )

    assert len(overdue) == 1

    assert overdue.iloc[0]["ticket_id"] == 3

    assert overdue.iloc[0]["priority"] == "Critical"

    assert overdue.iloc[0]["hours_overdue"] == (
        pytest.approx(8.0, abs=0.1)
    )


def test_application_performance(prepared_tickets):

    performance = analyze_application_performance(
        prepared_tickets
    )

    assert performance["total_tickets"].sum() == 5

    network = performance.loc[
        performance["application"] == "Network Services"
    ].iloc[0]

    assert network["total_tickets"] == 2

    assert network["completed_tickets"] == 2

    assert network["resolution_rate"] == 100.0

    assert network["average_resolution_hours"] == 20.0

    assert network["sla_compliance_rate"] == 50.0


def test_department_performance(prepared_tickets):

    performance = analyze_department_performance(
        prepared_tickets
    )

    assert performance["total_tickets"].sum() == 5

    phlebotomy = performance.loc[
        performance["department"] == "Phlebotomy"
    ].iloc[0]

    assert phlebotomy["total_tickets"] == 2

    assert phlebotomy["critical_tickets"] == 2

    assert phlebotomy["overdue_tickets"] == 1

    assert phlebotomy["resolution_rate"] == 50.0

    assert phlebotomy["sla_compliance_rate"] == 100.0


def test_priority_distribution(prepared_tickets):

    distribution = analyze_priority_distribution(
        prepared_tickets
    )

    counts = distribution.set_index(
        "priority"
    )["total_tickets"].to_dict()

    assert counts == {
        "Critical": 2,
        "High": 1,
        "Medium": 1,
        "Low": 1
    }


def test_incident_matrix(prepared_tickets):

    matrix = analyze_application_department_matrix(
        prepared_tickets
    )

    assert matrix.loc["Total", "Total"] == 5

    assert matrix.loc[
        "Phlebotomy",
        "Epic EMR"
    ] == 1

    assert matrix.loc[
        "Radiology",
        "Network Services"
    ] == 2


def test_monthly_trends(prepared_tickets):

    monthly = analyze_monthly_trends(
        prepared_tickets
    )

    assert monthly["tickets_created"].sum() == 5

    assert monthly["tickets_resolved"].sum() == 3

    assert monthly["sla_met"].sum() == 2

    assert monthly["sla_breached"].sum() == 1

    assert monthly.iloc[-1]["estimated_backlog"] == 2

    assert bool(
        monthly.iloc[-1]["is_partial_month"]
    )


@pytest.mark.parametrize(
    "filters,expected_count",
    [
        ({"priority": "Critical"}, 2),
        ({"department": "Phlebotomy"}, 2),
        ({"status": "Resolved"}, 2),
        ({"application": "Network Services"}, 2),
        (
            {
                "priority": "Critical",
                "status": "Open"
            },
            1
        ),
        ({"date_range": "30"}, 5),
        ({"application": "Nonexistent"}, 0)
    ]
)
def test_dashboard_filters(
    prepared_tickets,
    filters,
    expected_count
):

    filtered = filter_ticket_data(
        prepared_tickets,
        **filters
    )

    assert len(filtered) == expected_count


def test_invalid_date_range(prepared_tickets):

    with pytest.raises(
        ValueError,
        match="Invalid date range"
    ):

        filter_ticket_data(
            prepared_tickets,
            date_range="invalid"
        )

def test_empty_dataset(prepared_tickets):

    empty = prepared_tickets.iloc[0:0].copy()

    metrics = calculate_performance_metrics(empty)

    sla = calculate_sla_metrics(empty)

    assert metrics["total_tickets"] == 0

    assert metrics["completed_tickets"] == 0

    assert metrics["average_resolution_hours"] is None

    assert sla["sla_compliance_rate"] is None

    assert get_overdue_tickets(empty).empty

    assert analyze_monthly_trends(empty).empty

    assert analyze_application_performance(empty).empty

    assert analyze_department_performance(empty).empty

    assert analyze_application_department_matrix(
        empty
    ).empty
