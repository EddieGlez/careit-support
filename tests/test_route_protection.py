
import pytest


pytestmark = pytest.mark.integration


@pytest.fixture
def anonymous_client(
    isolated_test_database,
    monkeypatch
):

    from app import app

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    with app.test_client() as client:

        yield client


# ==============================
# PROTECTED HTML PAGES
# ==============================

@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/tickets",
        "/tickets/new",
        "/tickets/1",
        "/analytics",
        "/reports"
    ]
)
def test_protected_page_redirect(
    anonymous_client,
    path
):

    response = anonymous_client.get(path)

    assert response.status_code == 302

    assert response.headers["Location"] == "/login"


# ==============================
# PROTECTED READ API ENDPOINTS
# ==============================

@pytest.mark.parametrize(
    "path",
    [
        "/api/health",
        "/api/tickets",
        "/api/tickets/1",
        "/api/analytics/dashboard",
        "/api/analytics/filters",
        "/api/reports/operational_summary/csv",
        "/api/auth/me"
    ]
)
def test_protected_api_requires_login(
    anonymous_client,
    path
):

    response = anonymous_client.get(path)

    assert response.status_code == 401

    assert response.is_json

    assert response.get_json()["error"] == (
        "Authentication required"
    )


# ==============================
# PROTECTED WRITE API ENDPOINTS
# ==============================

@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", "/api/tickets"),
        ("PUT", "/api/tickets/1"),
        ("DELETE", "/api/tickets/1"),
        ("POST", "/api/ai/analyze"),
        ("POST", "/api/tickets/1/analyze"),
        ("POST", "/api/analytics/insights"),
        ("POST", "/api/auth/logout")
    ]
)
def test_write_api_requires_login(
    anonymous_client,
    method,
    path
):

    response = anonymous_client.open(
        path,
        method=method,
        json={}
    )

    assert response.status_code == 401


# ==============================
# PUBLIC ENDPOINTS
# ==============================

def test_login_page_remains_public(
    anonymous_client
):

    response = anonymous_client.get("/login")

    assert response.status_code == 200


def test_csrf_endpoint_remains_public(
    anonymous_client
):

    response = anonymous_client.get(
        "/api/auth/csrf"
    )

    assert response.status_code == 200

    assert response.get_json()["csrf_token"]


def test_login_stylesheet_remains_public(
    anonymous_client
):

    response = anonymous_client.get(
        "/static/css/login.css"
    )

    assert response.status_code == 200


def test_login_javascript_remains_public(
    anonymous_client
):

    response = anonymous_client.get(
        "/static/js/login.js"
    )

    assert response.status_code == 200
