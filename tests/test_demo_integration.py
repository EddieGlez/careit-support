
import time

import pytest

from unittest.mock import patch

from database import connect_database


# ==============================
# HELPER FUNCTIONS
# ==============================

def get_csrf_headers(client):

    response = client.get(
        "/api/auth/csrf"
    )

    assert response.status_code == 200

    return {

        "X-CSRFToken":
            response.get_json()["csrf_token"]

    }


def update_demo_account(
    user_id,
    role="viewer",
    active=True
):

    connection = connect_database()

    cursor = connection.cursor()

    try:

        cursor.execute(

            """
            UPDATE users
            SET role = %s,
                is_active = %s
            WHERE user_id = %s
            """,

            (role, active, user_id)

        )

        connection.commit()

    finally:

        cursor.close()
        connection.close()


# ==============================
# DEMO LOGIN
# ==============================

def test_successful_demo_login(
    authenticated_demo_client,
    demo_test_account
):

    response = authenticated_demo_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 200

    user = response.get_json()

    assert user["user_id"] == (
        demo_test_account["user_id"]
    )

    assert user["role"] == "viewer"

    with authenticated_demo_client.session_transaction() as session:

        assert session["is_demo"] is True

        assert session["demo_expires_at"] > time.time()

        assert session["_user_id"] == str(
            demo_test_account["user_id"]
        )


def test_demo_login_without_csrf(demo_client):

    response = demo_client.post(
        "/api/auth/demo"
    )

    assert response.status_code == 400


def test_demo_login_invalid_csrf(demo_client):

    response = demo_client.post(

        "/api/auth/demo",

        headers={
            "X-CSRFToken": "invalid-token"
        }

    )

    assert response.status_code == 400


def test_demo_endpoint_rejects_get(demo_client):

    response = demo_client.get(
        "/api/auth/demo"
    )

    assert response.status_code == 405


def test_disabled_demo_login(
    demo_client,
    monkeypatch
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "false"
    )

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client)

    )

    assert response.status_code == 404


def test_missing_demo_configuration(
    demo_client,
    monkeypatch
):

    monkeypatch.delenv(
        "DEMO_USER_ID",
        raising=False
    )

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client)

    )

    assert response.status_code == 503


def test_missing_demo_account(demo_client):

    with patch(
        "demo_service.get_user_by_id",
        return_value=None
    ):

        response = demo_client.post(

            "/api/auth/demo",

            headers=get_csrf_headers(demo_client)

        )

        assert response.status_code == 503


def test_inactive_demo_account(
    demo_client,
    demo_test_account
):

    update_demo_account(

        demo_test_account["user_id"],

        active=False

    )

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client)

    )

    assert response.status_code == 503


# ==============================
# PREVENT PRIVILEGE ESCALATION
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst"]
)
def test_privileged_demo_account_rejected(
    demo_client,
    demo_test_account,
    role
):

    update_demo_account(

        demo_test_account["user_id"],

        role=role

    )

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client)

    )

    assert response.status_code == 503


def test_demo_login_ignores_requested_role(
    demo_client
):

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client),

        json={

            "role": "admin",

            "user_id": 1,

            "is_demo": False

        }

    )

    assert response.status_code == 200

    assert response.get_json()["role"] == "viewer"

    assert response.get_json()["is_demo"] is True

    me_response = demo_client.get(
        "/api/auth/me"
    )

    assert me_response.get_json()["role"] == "viewer"


def test_existing_demo_session_not_replaced(
    authenticated_demo_client
):

    client = authenticated_demo_client

    response = client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(client)

    )

    assert response.status_code == 409


def test_existing_admin_session_not_replaced(
    admin_client
):

    response = admin_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(admin_client)

    )

    assert response.status_code == 409

    me_response = admin_client.get(
        "/api/auth/me"
    )

    assert me_response.status_code == 200

    assert me_response.get_json()["role"] == "admin"


# ==============================
# PASSWORD LOGIN RESTRICTIONS
# ==============================

@pytest.mark.parametrize(
    "demo_enabled",
    ["true", "false"]
)
def test_demo_password_login_rejected(
    demo_client,
    demo_test_account,
    monkeypatch,
    demo_enabled
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        demo_enabled
    )

    response = demo_client.post(

        "/api/auth/login",

        headers=get_csrf_headers(demo_client),

        json={

            "email": demo_test_account["email"],

            "password":
                demo_test_account["password"]

        }

    )

    assert response.status_code == 401

    me_response = demo_client.get(
        "/api/auth/me"
    )

    assert me_response.status_code == 401


# ==============================
# READ-ONLY ACCESS
# ==============================

@pytest.mark.parametrize(
    "endpoint",
    [
        "/",
        "/tickets",
        "/analytics",
        "/reports",
        "/api/tickets",
        "/api/analytics/dashboard",
        "/api/analytics/filters",
        "/api/reports/operational_summary/csv"
    ]
)
def test_demo_read_access(
    authenticated_demo_client,
    endpoint
):

    response = authenticated_demo_client.get(
        endpoint
    )

    assert response.status_code == 200


# ==============================
# RESTRICTED OPERATIONS
# ==============================

@pytest.mark.parametrize(
    "method,endpoint",
    [
        ("POST", "/api/tickets"),
        ("PUT", "/api/tickets/1"),
        ("DELETE", "/api/tickets/1"),
        ("POST", "/api/tickets/1/analyze"),
        ("POST", "/api/ai/analyze"),
        ("POST", "/api/analytics/insights")
    ]
)
def test_demo_mutations_denied(
    authenticated_demo_client,
    method,
    endpoint
):

    client = authenticated_demo_client

    response = client.open(

        endpoint,

        method=method,

        json={},

        headers=get_csrf_headers(client)

    )

    assert response.status_code == 403

    assert response.get_json()["error"] == (
        "Permission denied"
    )


def test_demo_new_ticket_page_denied(
    authenticated_demo_client
):

    response = authenticated_demo_client.get(
        "/tickets/new"
    )

    assert response.status_code == 403


# ==============================
# PREVENT UNAUTHORIZED AI COSTS
# ==============================

@pytest.mark.parametrize(
    "endpoint,service_name",
    [
        (
            "/api/tickets/1/analyze",
            "app.analyze_ticket"
        ),
        (
            "/api/ai/analyze",
            "app.analyze_ticket"
        ),
        (
            "/api/analytics/insights",
            "app.generate_operational_insights"
        )
    ]
)
def test_demo_cannot_invoke_ai(
    authenticated_demo_client,
    endpoint,
    service_name
):

    client = authenticated_demo_client

    with patch(service_name) as mock_service:

        response = client.post(

            endpoint,

            json={},

            headers=get_csrf_headers(client)

        )

        assert response.status_code == 403

        mock_service.assert_not_called()


# ==============================
# SESSION EXPIRATION
# ==============================

def test_expired_demo_session(
    authenticated_demo_client
):

    client = authenticated_demo_client

    with client.session_transaction() as session:

        session["demo_expires_at"] = (
            int(time.time()) - 1
        )

    response = client.get("/api/auth/me")

    assert response.status_code == 401

    page_response = client.get("/")

    assert page_response.status_code == 302

    assert "/login" in page_response.location


def test_missing_demo_expiration(
    authenticated_demo_client
):

    client = authenticated_demo_client

    with client.session_transaction() as session:

        session.pop("demo_expires_at", None)

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_missing_demo_session_marker(
    authenticated_demo_client
):

    client = authenticated_demo_client

    with client.session_transaction() as session:

        session.pop("is_demo", None)

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_disabled_demo_invalidates_session(
    authenticated_demo_client,
    monkeypatch
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "false"
    )

    response = authenticated_demo_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_deactivated_demo_invalidates_session(
    authenticated_demo_client,
    demo_test_account
):

    update_demo_account(

        demo_test_account["user_id"],

        active=False

    )

    response = authenticated_demo_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "role",
    ["admin", "analyst"]
)
def test_demo_role_change_invalidates_session(
    authenticated_demo_client,
    demo_test_account,
    role
):

    update_demo_account(

        demo_test_account["user_id"],

        role=role

    )

    response = authenticated_demo_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_demo_user_id_change_invalidates_session(
    authenticated_demo_client,
    demo_test_account,
    monkeypatch
):

    monkeypatch.setenv(

        "DEMO_USER_ID",

        str(demo_test_account["user_id"] + 1)

    )

    response = authenticated_demo_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


# ==============================
# DEMO LOGOUT
# ==============================

def test_demo_logout(
    authenticated_demo_client
):

    client = authenticated_demo_client

    response = client.post(

        "/api/auth/logout",

        headers=get_csrf_headers(client)

    )

    assert response.status_code == 200

    with client.session_transaction() as session:

        assert "is_demo" not in session

        assert "demo_expires_at" not in session

        assert "_user_id" not in session

    response = client.get("/api/auth/me")

    assert response.status_code == 401


# ==============================
# DEMO FRONTEND VISIBILITY
# ==============================

@pytest.mark.parametrize(
    "enabled,expected_visible",
    [
        ("true", True),
        ("false", False)
    ]
)
def test_demo_login_button_visibility(
    demo_client,
    monkeypatch,
    enabled,
    expected_visible
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        enabled
    )

    response = demo_client.get("/login")

    assert response.status_code == 200

    assert (

        b'id="demoLoginButton"' in response.data

    ) is expected_visible


def test_demo_banner_visible(
    authenticated_demo_client
):

    response = authenticated_demo_client.get("/")

    assert response.status_code == 200

    assert b"Portfolio Demonstration" in response.data


def test_regular_viewer_has_no_demo_banner(
    viewer_client
):

    response = viewer_client.get("/")

    assert response.status_code == 200

    assert b"Portfolio Demonstration" not in response.data


def test_demo_navigation_restrictions(
    authenticated_demo_client
):

    response = authenticated_demo_client.get(
        "/tickets"
    )

    assert response.status_code == 200

    assert b'href="/tickets/new"' not in response.data


def test_demo_ai_button_hidden(
    authenticated_demo_client
):

    response = authenticated_demo_client.get(
        "/analytics"
    )

    assert response.status_code == 200

    assert b'id="generateInsightsButton"' not in response.data


# ==============================
# RESPONSE CACHING
# ==============================

def test_demo_login_cache_control(
    demo_client
):

    response = demo_client.post(

        "/api/auth/demo",

        headers=get_csrf_headers(demo_client)

    )

    assert response.status_code == 200

    assert "no-store" in response.headers.get(
        "Cache-Control",
        ""
    )
