
import pytest

from unittest.mock import patch


# ==============================
# REQUEST SIZE CONFIGURATION
# ==============================

def test_request_size_limit():

    from app import app

    assert app.config[
        "MAX_CONTENT_LENGTH"
    ] == 65536


# ==============================
# HTTP SECURITY HEADERS
# ==============================

def test_security_headers():

    from app import app

    client = app.test_client()

    response = client.get(
        "/api/auth/csrf"
    )

    assert response.status_code == 200

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"

    assert response.headers[
        "X-Frame-Options"
    ] == "DENY"

    assert response.headers[
        "Referrer-Policy"
    ] == "strict-origin-when-cross-origin"

    assert response.headers[
        "Permissions-Policy"
    ] == "camera=(), microphone=(), geolocation=()"


# ==============================
# AI GENERATION PROTECTION
# ==============================

@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/ai/analyze",
        "/api/tickets/999999/analyze",
        "/api/analytics/insights"
    ]
)
def test_disabled_ai_generation(
    authenticated_client,
    monkeypatch,
    endpoint
):

    from app import app

    monkeypatch.setitem(
        app.config,
        "AI_GENERATION_ENABLED",
        False
    )

    with patch(
        "app.analyze_ticket"
    ) as ticket_ai, patch(
        "app.generate_operational_insights"
    ) as insights_ai:

        response = authenticated_client.post(
            endpoint,
            json={}
        )

        assert response.status_code == 403

        assert response.is_json

        assert response.get_json()["code"] == (
            "ai_generation_disabled"
        )

        assert response.headers.get(
            "Cache-Control"
        ) == "no-store"

        ticket_ai.assert_not_called()

        insights_ai.assert_not_called()


# ==============================
# OVERSIZED REQUEST PROTECTION
# ==============================

def test_oversized_request_rejected(
    authenticated_client
):

    response = authenticated_client.post(

        "/api/tickets",

        json={
            "description": "x" * 70000
        }

    )

    assert response.status_code == 413

    assert response.is_json

    assert response.get_json()["code"] == (
        "request_too_large"
    )

    assert response.headers.get(
        "Cache-Control"
    ) == "no-store"
