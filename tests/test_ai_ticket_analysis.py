
import pytest

from unittest.mock import Mock
from openai import OpenAIError

from database import connect_database


pytestmark = pytest.mark.integration


# ==============================
# MOCK AI RESPONSE
# ==============================

@pytest.fixture
def mock_ai_analysis():

    return {
        "category": "Connectivity",
        "suggested_priority": "High",
        "reasoning": (
            "The reported connectivity issue "
            "may affect application availability."
        ),
        "recommendations": [
            "Verify network connectivity.",
            "Review application logs.",
            "Confirm normal operation."
        ]
    }


# ==============================
# AI TEST TICKET
# ==============================

@pytest.fixture
def ai_test_ticket(
    crud_client,
    test_ticket_payload
):

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 201

    return response.get_json()["ticket_id"]


def fetch_ai_ticket(ticket_id):

    connection = connect_database()

    try:
        cursor = connection.cursor(
            dictionary=True
        )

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
# SUCCESSFUL AI ANALYSIS
# ==============================

def test_successful_ticket_ai_analysis(
    crud_client,
    ai_test_ticket,
    mock_ai_analysis,
    monkeypatch
):

    mock_analyze = Mock(
        return_value=mock_ai_analysis
    )

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    response = crud_client.post(
        f"/api/tickets/{ai_test_ticket}/analyze"
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    data = response.get_json()

    assert data["cached"] is False

    assert data["analysis"] == mock_ai_analysis

    mock_analyze.assert_called_once()

    ticket = fetch_ai_ticket(ai_test_ticket)

    assert ticket["ai_category"] == "Connectivity"

    assert ticket["ai_suggested_priority"] == "High"

    assert ticket["ai_recommendations"] is not None

    assert "Verify network connectivity." in (
        ticket["ai_recommendations"]
    )

    assert ticket["priority"] == "Medium"

    assert ticket["status"] == "Open"


# ==============================
# CACHED AI ANALYSIS
# ==============================

def test_cached_ticket_ai_analysis(
    crud_client,
    ai_test_ticket,
    mock_ai_analysis,
    monkeypatch
):

    mock_analyze = Mock(
        return_value=mock_ai_analysis
    )

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    first_response = crud_client.post(
        f"/api/tickets/{ai_test_ticket}/analyze"
    )

    assert first_response.status_code == 200

    assert first_response.get_json()[
        "cached"
    ] is False

    second_response = crud_client.post(
        f"/api/tickets/{ai_test_ticket}/analyze"
    )

    assert second_response.status_code == 200

    data = second_response.get_json()

    assert data["cached"] is True

    assert data["category"] == "Connectivity"

    assert data["suggested_priority"] == "High"

    mock_analyze.assert_called_once()


# ==============================
# NONEXISTENT TICKET ANALYSIS
# ==============================

def test_analyze_nonexistent_ticket(
    crud_client,
    monkeypatch
):

    mock_analyze = Mock()

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    response = crud_client.post(
        "/api/tickets/2147483647/analyze"
    )

    assert response.status_code == 404

    mock_analyze.assert_not_called()


# ==============================
# AI SERVICE FAILURE
# ==============================

def test_ticket_ai_service_failure(
    crud_client,
    ai_test_ticket,
    monkeypatch
):

    original_ticket = fetch_ai_ticket(
        ai_test_ticket
    )

    mock_analyze = Mock(
        side_effect=OpenAIError(
            "Simulated AI service failure"
        )
    )

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    response = crud_client.post(
        f"/api/tickets/{ai_test_ticket}/analyze"
    )

    assert response.status_code == 503

    assert "error" in response.get_json()

    mock_analyze.assert_called_once()

    updated_ticket = fetch_ai_ticket(
        ai_test_ticket
    )

    assert updated_ticket == original_ticket


def test_unexpected_ticket_ai_error(
    crud_client,
    ai_test_ticket,
    monkeypatch
):

    original_ticket = fetch_ai_ticket(
        ai_test_ticket
    )

    mock_analyze = Mock(
        side_effect=RuntimeError(
            "Simulated unexpected error"
        )
    )

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    response = crud_client.post(
        f"/api/tickets/{ai_test_ticket}/analyze"
    )

    assert response.status_code == 500

    assert "error" in response.get_json()

    assert fetch_ai_ticket(
        ai_test_ticket
    ) == original_ticket


# ==============================
# AI PREVIEW ENDPOINT
# ==============================

def test_successful_ai_preview(
    crud_client,
    test_ticket_payload,
    mock_ai_analysis,
    monkeypatch
):

    mock_analyze = Mock(
        return_value=mock_ai_analysis
    )

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    before = crud_client.get(
        "/api/health"
    ).get_json()["total_tickets"]

    response = crud_client.post(
        "/api/ai/analyze",
        json=test_ticket_payload
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    assert response.get_json()[
        "analysis"
    ] == mock_ai_analysis

    mock_analyze.assert_called_once()

    after = crud_client.get(
        "/api/health"
    ).get_json()["total_tickets"]

    assert after == before


# ==============================
# AI PREVIEW VALIDATION
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("title", ""),
        ("title", "A" * 201),
        ("description", ""),
        ("description", "A" * 3001),
        ("application_id", -1),
        ("department_id", -1),
        ("application_id", 2147483647),
        ("department_id", 2147483647)
    ]
)
def test_invalid_ai_preview_input(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value,
    monkeypatch
):

    mock_analyze = Mock()

    monkeypatch.setattr(
        "app.analyze_ticket",
        mock_analyze
    )

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/ai/analyze",
        json=payload
    )

    assert response.status_code == 400

    mock_analyze.assert_not_called()

