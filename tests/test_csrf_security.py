
import pytest


# ==================================================
# PUBLIC CSRF TEST CLIENT
# ==================================================

@pytest.fixture
def raw_client():

    from app import app

    return app.test_client()


# ==================================================
# PUBLIC TOKEN RETRIEVAL
# ==================================================

def test_public_csrf_token_retrieval(raw_client):

    response = raw_client.get("/api/auth/csrf")

    assert response.status_code == 200
    assert response.is_json

    token = response.get_json()["csrf_token"]

    assert isinstance(token, str)
    assert token.strip()

    assert response.headers.get(
        "Cache-Control"
    ) == "no-store"


# ==================================================
# PUBLIC AUTHENTICATION ENDPOINT PROTECTION
# ==================================================

@pytest.mark.parametrize("endpoint", [
    "/api/auth/login",
    "/api/auth/demo"
])
def test_public_post_requires_csrf(
    raw_client,
    endpoint
):

    response = raw_client.post(
        endpoint,
        json={}
    )

    assert response.status_code == 400
    assert response.is_json

    assert response.get_json()["code"] == (
        "csrf_failed"
    )


# ==================================================
# INVALID TOKEN REJECTION
# ==================================================

def test_invalid_csrf_token_rejected(raw_client):

    raw_client.get("/api/auth/csrf")

    response = raw_client.post(

        "/api/auth/login",

        json={},

        headers={
            "X-CSRFToken": "invalid-token"
        }

    )

    assert response.status_code == 400

    assert response.get_json()["code"] == (
        "csrf_failed"
    )


# ==================================================
# VALID TOKEN ACCEPTANCE
# ==================================================

def test_valid_csrf_token_accepted(raw_client):

    token_response = raw_client.get(
        "/api/auth/csrf"
    )

    assert token_response.status_code == 200

    token = token_response.get_json()[
        "csrf_token"
    ]

    response = raw_client.post(

        "/api/auth/login",

        json={},

        headers={
            "X-CSRFToken": token
        }

    )

    assert response.status_code == 400

    payload = response.get_json()

    assert payload.get("code") != "csrf_failed"

    assert payload["error"] == (
        "Email and password are required"
    )


# ==================================================
# CROSS-SESSION TOKEN PROTECTION
# ==================================================

def test_cross_session_csrf_token_rejected():

    from app import app

    client_a = app.test_client()
    client_b = app.test_client()

    response_a = client_a.get("/api/auth/csrf")
    response_b = client_b.get("/api/auth/csrf")

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    token_a = response_a.get_json()["csrf_token"]
    token_b = response_b.get_json()["csrf_token"]

    assert token_a != token_b

    response = client_b.post(

        "/api/auth/login",

        json={},

        headers={
            "X-CSRFToken": token_a
        }

    )

    assert response.status_code == 400

    assert response.get_json()["code"] == (
        "csrf_failed"
    )


# ==================================================
# SECURITY RESPONSE CACHE PROTECTION
# ==================================================

def test_csrf_error_not_cached(raw_client):

    response = raw_client.post(
        "/api/auth/login",
        json={}
    )

    assert response.status_code == 400
    assert response.is_json

    assert response.headers.get(
        "Cache-Control"
    ) == "no-store"

    assert response.get_json()["code"] == (
        "csrf_failed"
    )


# ==================================================
# AUTHENTICATION BEFORE CSRF
# ==================================================

def test_authentication_precedes_csrf(raw_client):

    response = raw_client.post(
        "/api/tickets",
        json={}
    )

    assert response.status_code == 401

    assert response.get_json()["error"] == (
        "Authentication required"
    )


# ==================================================
# GLOBAL PROTECTION OF AUTHENTICATED MUTATIONS
# ==================================================

@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("POST", "/api/tickets"),
        ("PUT", "/api/tickets/999999"),
        ("DELETE", "/api/tickets/999999"),
        ("POST", "/api/ai/analyze"),
        ("POST", "/api/tickets/999999/analyze"),
        ("POST", "/api/analytics/insights"),
        ("POST", "/api/auth/logout")
    ]
)
def test_authenticated_mutations_require_csrf(
    logged_in_security_client,
    method,
    endpoint,
    monkeypatch
):

    client = logged_in_security_client

    def unexpected_execution(*args, **kwargs):

        pytest.fail(
            "Protected operation executed "
            "without CSRF validation."
        )

    for service_name in [

        "create_ticket",
        "update_ticket",
        "delete_ticket",
        "get_ticket_by_id",
        "get_prepared_dataset",
        "analyze_ticket",
        "generate_operational_insights",
        "logout_user"

    ]:

        monkeypatch.setattr(
            f"app.{service_name}",
            unexpected_execution
        )

    response = client.open(

        endpoint,

        method=method,

        json={}

    )

    assert response.status_code == 400
    assert response.is_json

    assert response.get_json()["code"] == (
        "csrf_failed"
    )

    assert response.headers.get(
        "Cache-Control"
    ) == "no-store"

    # Rejected requests must not end the session.

    identity_response = client.get(
        "/api/auth/me"
    )

    assert identity_response.status_code == 200


# ==================================================
# CSRF DOES NOT BYPASS RBAC
# ==================================================

def test_valid_csrf_preserves_viewer_restrictions(
    viewer_client
):

    token_response = viewer_client.get(
        "/api/auth/csrf"
    )

    assert token_response.status_code == 200

    token = token_response.get_json()[
        "csrf_token"
    ]

    response = viewer_client.post(

        "/api/tickets",

        json={},

        headers={
            "X-CSRFToken": token
        }

    )

    assert response.status_code == 403

    assert response.get_json()["error"] == (
        "Permission denied"
    )


# ==================================================
# READ-ONLY REQUESTS DO NOT REQUIRE CSRF
# ==================================================

def test_authenticated_read_without_csrf(
    logged_in_security_client
):

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 200

    assert response.get_json()["role"] == "admin"
