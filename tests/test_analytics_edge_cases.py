
import pytest
import pandas as pd

from data_analysis import (
    prepare_ticket_data,
    calculate_sla_compliance,
    calculate_sla_metrics,
    filter_ticket_data,
    get_overdue_tickets,
    analyze_priority_distribution
)


pytestmark = pytest.mark.unit


# ==============================
# ANALYTICAL TEST DATA
# ==============================

@pytest.fixture
def make_analytics_dataset():

    def make_dataset(**overrides):

        now = pd.Timestamp.now().floor("s")

        ticket = {
            "ticket_id": 1,
            "title": "Fictional QA incident",
            "application": "Test Application",
            "department": "Test Department",
            "priority": "High",
            "status": "Open",
            "created_at": now - pd.Timedelta(hours=2),
            "updated_at": now,
            "resolved_at": None,
            "ai_category": None,
            "ai_suggested_priority": None
        }

        ticket.update(overrides)

        return pd.DataFrame([ticket])

    return make_dataset


# ==============================
# SLA BOUNDARY TESTS
# ==============================

@pytest.mark.parametrize(
    "priority,target_hours",
    [
        ("Critical", 4),
        ("High", 24),
        ("Medium", 48),
        ("Low", 72)
    ]
)
@pytest.mark.parametrize(
    "extra_seconds,expected_status",
    [
        (-1, "Met"),
        (0, "Met"),
        (1, "Breached")
    ]
)
def test_completed_ticket_sla_boundaries(
    make_analytics_dataset,
    priority,
    target_hours,
    extra_seconds,
    expected_status
):

    created_at = (
        pd.Timestamp.now().floor("s")
        - pd.Timedelta(days=7)
    )

    resolved_at = created_at + pd.Timedelta(
        hours=target_hours,
        seconds=extra_seconds
    )

    df = make_analytics_dataset(
        priority=priority,
        status="Resolved",
        created_at=created_at,
        resolved_at=resolved_at
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == expected_status


# ==============================
# ACTIVE TICKET SLA TESTS
# ==============================

@pytest.mark.parametrize(
    "priority,target_hours",
    [
        ("Critical", 4),
        ("High", 24),
        ("Medium", 48),
        ("Low", 72)
    ]
)
def test_active_overdue_tickets(
    make_analytics_dataset,
    priority,
    target_hours
):

    df = make_analytics_dataset(
        priority=priority,
        status="Open",
        created_at=(
            pd.Timestamp.now()
            - pd.Timedelta(hours=target_hours + 2)
        )
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == "Overdue"


@pytest.mark.parametrize(
    "priority,target_hours",
    [
        ("Critical", 4),
        ("High", 24),
        ("Medium", 48),
        ("Low", 72)
    ]
)
def test_active_tickets_within_sla(
    make_analytics_dataset,
    priority,
    target_hours
):

    df = make_analytics_dataset(
        priority=priority,
        status="In Progress",
        created_at=(
            pd.Timestamp.now()
            - pd.Timedelta(hours=target_hours / 2)
        )
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == "Within SLA"


# ==============================
# INVALID ANALYTICAL DATA
# ==============================

@pytest.mark.parametrize(
    "overrides",
    [
        {
            "priority": "Unknown"
        },
        {
            "status": "Invalid Status"
        },
        {
            "created_at": "invalid-date"
        },
        {
            "created_at": None
        },
        {
            "status": "Resolved",
            "resolved_at": None
        },
        {
            "status": "Closed",
            "resolved_at": "invalid-date"
        }
    ]
)
def test_invalid_data_has_unknown_sla(
    make_analytics_dataset,
    overrides
):

    df = make_analytics_dataset(**overrides)

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == "Unknown"


def test_future_ticket_creation_date(
    make_analytics_dataset
):

    df = make_analytics_dataset(
        created_at=(
            pd.Timestamp.now()
            + pd.Timedelta(days=1)
        )
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == "Unknown"


def test_resolution_before_creation(
    make_analytics_dataset
):

    created_at = (
        pd.Timestamp.now()
        - pd.Timedelta(days=2)
    )

    df = make_analytics_dataset(
        status="Resolved",
        created_at=created_at,
        resolved_at=(
            created_at - pd.Timedelta(hours=1)
        )
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    assert df.iloc[0]["sla_status"] == "Unknown"


# ==============================
# EMPTY AND FILTERED DATASETS
# ==============================

def test_empty_dataset_sla_metrics(
    make_analytics_dataset
):

    df = make_analytics_dataset()

    df = df.iloc[0:0].copy()

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    metrics = calculate_sla_metrics(df)

    assert metrics["sla_met"] == 0

    assert metrics["sla_breached"] == 0

    assert metrics["within_sla"] == 0

    assert metrics["overdue_tickets"] == 0

    assert metrics["evaluated_tickets"] == 0


def test_empty_overdue_ticket_dataset(
    make_analytics_dataset
):

    df = make_analytics_dataset()

    df = df.iloc[0:0].copy()

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    overdue = get_overdue_tickets(df)

    assert isinstance(overdue, pd.DataFrame)

    assert overdue.empty


def test_combined_matching_filters(
    make_analytics_dataset
):

    df = prepare_ticket_data(
        make_analytics_dataset()
    )

    filtered = filter_ticket_data(
        df,
        date_range="all",
        application="Test Application",
        department="Test Department",
        priority="High",
        status="Open"
    )

    assert len(filtered) == 1

    assert filtered.iloc[0]["ticket_id"] == 1


def test_combined_nonmatching_filters(
    make_analytics_dataset
):

    df = prepare_ticket_data(
        make_analytics_dataset()
    )

    filtered = filter_ticket_data(
        df,
        date_range="all",
        application="Test Application",
        department="Nonexistent Department",
        priority="High",
        status="Open"
    )

    assert filtered.empty


def test_filters_do_not_modify_original_dataset(
    make_analytics_dataset
):

    df = prepare_ticket_data(
        make_analytics_dataset()
    )

    original = df.copy(deep=True)

    filter_ticket_data(
        df,
        priority="Critical"
    )

    pd.testing.assert_frame_equal(
        df,
        original
    )


def test_invalid_analytical_date_range(
    make_analytics_dataset
):

    df = prepare_ticket_data(
        make_analytics_dataset()
    )

    with pytest.raises(
        ValueError,
        match="Invalid date range"
    ):

        filter_ticket_data(
            df,
            date_range="invalid"
        )


# ==============================
# UNKNOWN SLA METRICS
# ==============================

def test_unknown_sla_excluded_from_evaluation(
    make_analytics_dataset
):

    df = make_analytics_dataset(
        priority="Unknown"
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    metrics = calculate_sla_metrics(df)

    assert metrics["unknown_sla"] == 1

    assert metrics["evaluated_tickets"] == 0

    assert metrics["sla_met"] == 0

    assert metrics["sla_breached"] == 0


def test_unknown_sla_does_not_enter_overdue_queue(
    make_analytics_dataset
):

    df = make_analytics_dataset(
        priority="Unknown",
        created_at=(
            pd.Timestamp.now()
            - pd.Timedelta(days=30)
        )
    )

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    overdue = get_overdue_tickets(df)

    assert overdue.empty
