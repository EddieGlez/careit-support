
from datetime import timedelta
from unittest.mock import patch

import pytest

from database import connect_database


# ==============================
# AUTHENTICATION HELPERS
# ==============================

def csrf_headers(client):

    response = client.get("/api/auth/csrf")

    assert response.status_code == 200

    token = response.get_json()["csrf_token"]

    assert isinstance(token, str)
    assert token

    return {
        "X-CSRFToken": token
    }


def login(client, email, password):

    return client.post(

        "/api/auth/login",

        json={
            "email": email,
            "password": password
        },

        headers=csrf_headers(client)

    )


def update_test_user(
    user_id,
    role="admin",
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
# CREDENTIAL AUTHENTICATION
# ==============================

def test_valid_credentials(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    me_response = auth_security_client.get(
        "/api/auth/me"
    )

    assert me_response.status_code == 200

    assert me_response.get_json()["user_id"] == (
        test_admin_user["user_id"]
    )


def test_incorrect_password(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        "Incorrect Fictional Password!"

    )

    assert response.status_code == 401

    assert auth_security_client.get(
        "/api/auth/me"
    ).status_code == 401


def test_unknown_email(auth_security_client):

    response = login(

        auth_security_client,

        "unknown-security-user@example.invalid",

        "Fictional Unknown Password!"

    )

    assert response.status_code == 401


def test_inactive_account_rejected(
    auth_security_client,
    test_admin_user
):

    update_test_user(

        test_admin_user["user_id"],

        active=False

    )

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 401


def test_login_email_normalization(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        "  " + test_admin_user["email"].upper() + "  ",

        test_admin_user["password"]

    )

    assert response.status_code == 200


def test_password_is_case_sensitive(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"].swapcase()

    )

    assert response.status_code == 401


def test_account_enumeration_protection(
    auth_security_client,
    test_admin_user
):

    incorrect_password = login(

        auth_security_client,

        test_admin_user["email"],

        "Incorrect Fictional Password!"

    )

    unknown_account = login(

        auth_security_client,

        "unknown-security-user@example.invalid",

        "Incorrect Fictional Password!"

    )

    assert incorrect_password.status_code == 401

    assert unknown_account.status_code == 401

    assert (
        incorrect_password.get_json()
        == unknown_account.get_json()
    )


def test_login_updates_last_login(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    connection = connect_database()

    cursor = connection.cursor()

    try:

        cursor.execute(

            """
            SELECT last_login_at
            FROM users
            WHERE user_id = %s
            """,

            (test_admin_user["user_id"],)

        )

        row = cursor.fetchone()

        assert row is not None

        assert row[0] is not None

    finally:

        cursor.close()
        connection.close()


# ==============================
# LOGIN INPUT VALIDATION
# ==============================

@pytest.mark.parametrize(
    "payload",
    [

        {},

        {"email": "user@example.com"},

        {"password": "Fictional Password!"},

        {"email": "", "password": "Password"},

        {"email": "user@example.com", "password": ""},

        {"email": None, "password": "Password"},

        {"email": "user@example.com", "password": None},

        {"email": 123, "password": "Password"},

        {"email": "user@example.com", "password": 123},

        {"email": [], "password": "Password"},

        {"email": "user@example.com", "password": {}},

        ["invalid", "payload"]

    ]
)
def test_invalid_login_payload(
    auth_security_client,
    payload
):

    response = auth_security_client.post(

        "/api/auth/login",

        json=payload,

        headers=csrf_headers(auth_security_client)

    )

    assert response.status_code == 400


def test_malformed_json_login(
    auth_security_client
):

    response = auth_security_client.post(

        "/api/auth/login",

        data='{"email": invalid json',

        content_type="application/json",

        headers=csrf_headers(auth_security_client)

    )

    assert response.status_code == 400


def test_non_json_login(
    auth_security_client
):

    response = auth_security_client.post(

        "/api/auth/login",

        data="invalid login data",

        content_type="text/plain",

        headers=csrf_headers(auth_security_client)

    )

    assert response.status_code == 400


# ==============================
# AUTHENTICATION CSRF PROTECTION
# ==============================

def test_login_without_csrf(
    auth_security_client,
    test_admin_user
):

    response = auth_security_client.post(

        "/api/auth/login",

        json={
            "email": test_admin_user["email"],
            "password": test_admin_user["password"]
        }

    )

    assert response.status_code == 400


def test_login_with_invalid_csrf(
    auth_security_client,
    test_admin_user
):

    response = auth_security_client.post(

        "/api/auth/login",

        json={
            "email": test_admin_user["email"],
            "password": test_admin_user["password"]
        },

        headers={
            "X-CSRFToken": "invalid-csrf-token"
        }

    )

    assert response.status_code == 400


def test_login_with_foreign_csrf(
    auth_security_client,
    test_admin_user
):

    from app import app

    other_client = app.test_client()

    other_headers = csrf_headers(other_client)

    # Establish a different CSRF session.

    csrf_headers(auth_security_client)

    response = auth_security_client.post(

        "/api/auth/login",

        json={
            "email": test_admin_user["email"],
            "password": test_admin_user["password"]
        },

        headers=other_headers

    )

    assert response.status_code == 400


def test_logout_without_csrf(
    logged_in_security_client
):

    response = logged_in_security_client.post(
        "/api/auth/logout"
    )

    assert response.status_code == 400

    assert logged_in_security_client.get(
        "/api/auth/me"
    ).status_code == 200


def test_logout_with_invalid_csrf(
    logged_in_security_client
):

    response = logged_in_security_client.post(

        "/api/auth/logout",

        headers={
            "X-CSRFToken": "invalid-csrf-token"
        }

    )

    assert response.status_code == 400


def test_pre_login_csrf_cannot_be_reused(
    auth_security_client,
    test_admin_user
):

    client = auth_security_client

    old_headers = csrf_headers(client)

    response = client.post(

        "/api/auth/login",

        json={
            "email": test_admin_user["email"],
            "password": test_admin_user["password"]
        },

        headers=old_headers

    )

    assert response.status_code == 200

    logout_response = client.post(

        "/api/auth/logout",

        headers=old_headers

    )

    assert logout_response.status_code == 400



# ==============================
# SESSION SECURITY
# ==============================

def test_authenticated_session_identity(
    logged_in_security_client,
    test_admin_user
):

    with logged_in_security_client.session_transaction() as session:

        assert session["_user_id"] == str(
            test_admin_user["user_id"]
        )

        assert session["_fresh"] is True

        assert session.permanent is True


def test_pre_login_session_data_removed(
    auth_security_client,
    test_admin_user
):

    with auth_security_client.session_transaction() as session:

        session["pre_login_marker"] = "old-session"

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    with auth_security_client.session_transaction() as session:

        assert "pre_login_marker" not in session


def test_session_does_not_store_password(
    logged_in_security_client,
    test_admin_user
):

    with logged_in_security_client.session_transaction() as session:

        assert "password" not in session

        assert "password_hash" not in session

        assert test_admin_user["password"] not in str(
            dict(session)
        )


def test_missing_session_identity(
    logged_in_security_client
):

    with logged_in_security_client.session_transaction() as session:

        session.pop("_user_id", None)

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_invalid_session_identity(
    logged_in_security_client
):

    with logged_in_security_client.session_transaction() as session:

        session["_user_id"] = "invalid-user-id"

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_deleted_account_session_rejected(
    logged_in_security_client,
    test_admin_user
):

    connection = connect_database()

    cursor = connection.cursor()

    try:

        cursor.execute(

            """
            DELETE FROM users
            WHERE user_id = %s
            """,

            (test_admin_user["user_id"],)

        )

        connection.commit()

    finally:

        cursor.close()
        connection.close()

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_deactivated_account_session_rejected(
    logged_in_security_client,
    test_admin_user
):

    update_test_user(

        test_admin_user["user_id"],

        active=False

    )

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_role_change_updates_session_permissions(
    logged_in_security_client,
    test_admin_user
):

    update_test_user(

        test_admin_user["user_id"],

        role="viewer"

    )

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 200

    assert response.get_json()["role"] == "viewer"

    restricted_response = (
        logged_in_security_client.get("/tickets/new")
    )

    assert restricted_response.status_code == 403


def test_expired_session_cookie_rejected(
    logged_in_security_client,
    monkeypatch
):

    from app import app
    from itsdangerous import TimestampSigner

    # Make the signed session appear one hour older
    # without waiting for real-time expiration.

    original_timestamp = TimestampSigner.get_timestamp

    monkeypatch.setattr(

        TimestampSigner,

        "get_timestamp",

        lambda self: original_timestamp(self) + 3600

    )

    assert app.permanent_session_lifetime == timedelta(
        minutes=30
    )

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 401


def test_successful_logout(
    logged_in_security_client
):

    client = logged_in_security_client

    response = client.post(

        "/api/auth/logout",

        headers=csrf_headers(client)

    )

    assert response.status_code == 200

    with client.session_transaction() as session:

        assert "_user_id" not in session

        assert "_fresh" not in session

    assert client.get(
        "/api/auth/me"
    ).status_code == 401


def test_logout_protects_browser_pages(
    logged_in_security_client
):

    client = logged_in_security_client

    response = client.post(

        "/api/auth/logout",

        headers=csrf_headers(client)

    )

    assert response.status_code == 200

    page_response = client.get("/tickets")

    assert page_response.status_code == 302

    assert "/login" in page_response.location


def test_anonymous_logout_rejected(
    auth_security_client
):

    response = auth_security_client.post(

        "/api/auth/logout",

        headers=csrf_headers(auth_security_client)

    )

    assert response.status_code == 401



# ==============================
# SENSITIVE INFORMATION
# ==============================

def test_login_response_excludes_password(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    body = response.get_data(as_text=True)

    assert "password_hash" not in body

    assert test_admin_user["password"] not in body


def test_current_user_excludes_password(
    logged_in_security_client,
    test_admin_user
):

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "password" not in data

    assert "password_hash" not in data

    assert test_admin_user["password"] not in str(data)


# ==============================
# SESSION COOKIE SECURITY
# ==============================

def test_session_cookie_http_only(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    cookies = response.headers.getlist("Set-Cookie")

    session_cookies = [

        cookie for cookie in cookies

        if cookie.startswith("session=")

    ]

    assert session_cookies

    assert "HttpOnly" in session_cookies[0]


def test_session_cookie_same_site(
    auth_security_client,
    test_admin_user
):

    response = login(

        auth_security_client,

        test_admin_user["email"],

        test_admin_user["password"]

    )

    assert response.status_code == 200

    cookies = response.headers.getlist("Set-Cookie")

    session_cookies = [

        cookie for cookie in cookies

        if cookie.startswith("session=")

    ]

    assert session_cookies

    assert "SameSite=Lax" in session_cookies[0]


def test_production_secure_cookie_configuration(
    auth_security_client,
    monkeypatch
):

    from app import app

    monkeypatch.setitem(

        app.config,

        "SESSION_COOKIE_SECURE",

        True

    )

    response = auth_security_client.get(

        "/api/auth/csrf",

        base_url="https://localhost"

    )

    assert response.status_code == 200

    cookies = response.headers.getlist("Set-Cookie")

    session_cookies = [

        cookie for cookie in cookies

        if cookie.startswith("session=")

    ]

    assert session_cookies

    assert "; Secure" in session_cookies[0]


# ==============================
# AUTHENTICATION RESPONSE CACHING
# ==============================

@pytest.mark.parametrize(
    "endpoint",
    [

        "/login",

        "/api/auth/csrf"

    ]
)
def test_public_authentication_no_store(
    auth_security_client,
    endpoint
):

    response = auth_security_client.get(
        endpoint
    )

    assert response.status_code == 200

    assert "no-store" in response.headers.get(
        "Cache-Control",
        ""
    )


def test_current_user_no_store(
    logged_in_security_client
):

    response = logged_in_security_client.get(
        "/api/auth/me"
    )

    assert response.status_code == 200

    assert "no-store" in response.headers.get(
        "Cache-Control",
        ""
    )


# ==============================
# AUTHENTICATION DATABASE FAILURE
# ==============================

def test_login_database_failure(
    auth_security_client,
    test_admin_user
):

    import mysql.connector

    with patch(

        "app.authenticate_user",

        side_effect=mysql.connector.Error(
            "Simulated database failure"
        )

    ):

        response = login(

            auth_security_client,

            test_admin_user["email"],

            test_admin_user["password"]

        )

        assert response.status_code == 503

        assert "Simulated database failure" not in (
            response.get_data(as_text=True)
        )


def test_authenticated_login_page_redirect(
    logged_in_security_client
):

    response = logged_in_security_client.get(
        "/login"
    )

    assert response.status_code == 302
