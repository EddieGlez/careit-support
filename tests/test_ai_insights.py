
import pytest

from unittest.mock import patch

from app import app

from analytics_api import (
    get_prepared_dataset,
    get_dashboard_analytics
)

from ai_insights_service import (
    build_insights_context,
    OperationalInsights
)


MOCK_INSIGHTS = {

    "executive_summary":
        "Operational performance requires review.",

    "overall_assessment":
        "Needs Attention",

    "key_findings": [

        "Review overdue incident volume."

    ],

    "risks": [

        {

            "title":
                "Overdue incidents",

            "severity":
                "High",

            "evidence":
                "Review SLA statistics.",

            "potential_impact":
                "Extended service interruptions."

        }

    ],

    "recommendations": [

        {

            "title":
                "Review incident backlog",

            "priority":
                "High",

            "rationale":
                "Improve incident prioritization.",

            "action_steps": [

                "Review critical incidents.",

                "Confirm incident ownership."

            ]

        }

    ],

    "limitations": [

        "Fictional demonstration data."

    ]

}


@pytest.fixture
def client():

    with app.test_client() as client:

        yield client


def test_insights_schema():

    result = OperationalInsights(
        **MOCK_INSIGHTS
    )

    assert result.overall_assessment == (
        "Needs Attention"
    )

    assert len(result.risks) == 1

    assert len(result.recommendations) == 1


def test_insights_context():

    df = get_prepared_dataset()

    data = get_dashboard_analytics(df)

    context = build_insights_context(
        data,
        {}
    )

    assert context["operational_summary"][
        "total_tickets"
    ] == data["summary"]["total_tickets"]

    assert sum(

        context["overdue_by_priority"].values()

    ) == data["sla"]["overdue_tickets"]

    assert "overdue" not in context

    assert "ticket_id" not in context


def test_generate_insights(client):

    with patch(

        "app.generate_operational_insights",

        return_value={

            "insights": MOCK_INSIGHTS,

            "model": "mock-model"

        }

    ) as mock_ai:

        response = client.post(
            "/api/analytics/insights"
        )

        assert response.status_code == 200

        data = response.get_json()

        assert "insights" in data

        assert data["model"] == "mock-model"

        assert data["total_tickets"] > 0

        mock_ai.assert_called_once()


def test_filtered_insights(client):

    with patch(

        "app.generate_operational_insights",

        return_value={

            "insights": MOCK_INSIGHTS,

            "model": "mock-model"

        }

    ) as mock_ai:

        response = client.post(

            "/api/analytics/insights",

            query_string={

                "priority": "Critical"

            }

        )

        assert response.status_code == 200

        data = response.get_json()

        assert data["filters"]["priority"] == (
            "Critical"
        )

        analytical_data, filters = (
            mock_ai.call_args.args
        )

        summary = analytical_data["summary"]

        assert summary["critical_tickets"] == (
            summary["total_tickets"]
        )

        assert filters["priority"] == "Critical"

        mock_ai.assert_called_once()


def test_invalid_insights_filter(client):

    with patch(

        "app.generate_operational_insights"

    ) as mock_ai:

        response = client.post(

            "/api/analytics/insights",

            query_string={

                "priority": "Urgent"

            }

        )

        assert response.status_code == 400

        mock_ai.assert_not_called()


def test_empty_insights_dataset(client):

    with patch(

        "app.generate_operational_insights"

    ) as mock_ai:

        response = client.post(

            "/api/analytics/insights",

            query_string={

                "application":
                    "__nonexistent_application__"

            }

        )

        assert response.status_code == 400

        mock_ai.assert_not_called()


def test_insights_service_failure(client):

    with patch(

        "app.generate_operational_insights",

        side_effect=RuntimeError(
            "Simulated AI service failure"
        )

    ) as mock_ai:

        response = client.post(
            "/api/analytics/insights"
        )

        assert response.status_code == 500

        mock_ai.assert_called_once()


def test_insights_concurrent_request(client):

    from app import operational_insights_lock

    operational_insights_lock.acquire()

    try:

        with patch(

            "app.generate_operational_insights"

        ) as mock_ai:

            response = client.post(
                "/api/analytics/insights"
            )

            assert response.status_code == 409

            mock_ai.assert_not_called()

    finally:

        operational_insights_lock.release()
