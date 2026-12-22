import pandas as pd
import pytest

from pathlib import Path
from uuid import uuid4
from dotenv import dotenv_values
from database import connect_database
from auth_service import create_user

from flask.testing import FlaskClient
from werkzeug.datastructures import Headers


# ==================================================
# CSRF-AWARE TEST CLIENT
# ==================================================

class CSRFTestClient(FlaskClient):

    PROTECTED_METHODS = {
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    }

    def open(self, *args, **kwargs):

        include_csrf = kwargs.pop(
            "include_csrf",
            True
        )

        method = str(
            kwargs.get("method", "GET")
        ).upper()

        headers = Headers(
            kwargs.get("headers")
        )

        if (
            include_csrf
            and method in self.PROTECTED_METHODS
            and "X-CSRFToken" not in headers
            and "X-CSRF-Token" not in headers
        ):

            token_response = super().open(
                "/api/auth/csrf",
                method="GET"
            )

            assert token_response.status_code == 200

            token = token_response.get_json()[
                "csrf_token"
            ]

            assert isinstance(token, str)
            assert token

            headers["X-CSRFToken"] = token

            kwargs["headers"] = headers

        return super().open(*args, **kwargs)


@pytest.fixture
def sample_ticket_data():

    now = pd.Timestamp.now().floor("s")

    records = [

        {
            "ticket_id": 1,
            "title": "Authentication failure",
            "application": "Epic EMR",
            "department": "Phlebotomy",
            "priority": "Critical",
            "status": "Resolved",
            "created_at": now - pd.Timedelta(hours=10),
            "updated_at": now - pd.Timedelta(hours=8),
            "resolved_at": now - pd.Timedelta(hours=8),
            "ai_category": "Authentication",
            "ai_suggested_priority": "Critical"
        },

        {
            "ticket_id": 2,
            "title": "Network interruption",
            "application": "Network Services",
            "department": "Radiology",
            "priority": "High",
            "status": "Closed",
            "created_at": now - pd.Timedelta(hours=50),
            "updated_at": now - pd.Timedelta(hours=20),
            "resolved_at": now - pd.Timedelta(hours=20),
            "ai_category": None,
            "ai_suggested_priority": None
        },

        {
            "ticket_id": 3,
            "title": "Laboratory application error",
            "application": "Laboratory IS",
            "department": "Phlebotomy",
            "priority": "Critical",
            "status": "Open",
            "created_at": now - pd.Timedelta(hours=12),
            "updated_at": now - pd.Timedelta(hours=12),
            "resolved_at": None,
            "ai_category": None,
            "ai_suggested_priority": None
        },

        {
            "ticket_id": 4,
            "title": "Email access issue",
            "application": "Microsoft 365",
            "department": "Administration",
            "priority": "Medium",
            "status": "In Progress",
            "created_at": now - pd.Timedelta(hours=2),
            "updated_at": now - pd.Timedelta(hours=1),
            "resolved_at": None,
            "ai_category": None,
            "ai_suggested_priority": None
        },

        {
            "ticket_id": 5,
            "title": "Printer configuration",
            "application": "Network Services",
            "department": "Radiology",
            "priority": "Low",
            "status": "Resolved",
            "created_at": now - pd.Timedelta(hours=30),
            "updated_at": now - pd.Timedelta(hours=20),
            "resolved_at": now - pd.Timedelta(hours=20),
            "ai_category": "Hardware",
            "ai_suggested_priority": "Low"
        }

    ]

    return pd.DataFrame(records)


# ==============================
# ISOLATED DATABASE CONFIGURATION
# ==============================

@pytest.fixture
def isolated_test_database(monkeypatch):

    project_root = Path(__file__).resolve().parent.parent

    config_path = project_root / ".env.test"

    if not config_path.exists():
        pytest.fail(
            "Missing .env.test configuration file."
        )

    config = dotenv_values(config_path)

    required_fields = [
        "DB_HOST",
        "DB_PORT",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME"
    ]

    for field in required_fields:
        if not config.get(field):
            pytest.fail(
                f"Missing test configuration: {field}"
            )

    # Safety checks before connecting

    if config["DB_NAME"] != "careit_support_test":
        pytest.fail(
            "Unsafe test database configuration."
        )

    if config["DB_USER"] != "careit_test_user":
        pytest.fail(
            "Tests must use the dedicated test account."
        )

    # Temporarily switch database credentials

    for field in required_fields:
        monkeypatch.setenv(field, config[field])

    # Replace the real OpenAI API key

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "disabled-for-testing"
    )

    # Verify the actual database connection

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT DATABASE(), CURRENT_USER()"
            )

            database_name, database_user = cursor.fetchone()

            if database_name != "careit_support_test":
                pytest.fail(
                    "Connected to an unsafe database."
                )

            if not database_user.startswith(
                "careit_test_user@"
            ):
                pytest.fail(
                    "Connected with an unsafe account."
                )

        finally:
            cursor.close()

    finally:
        connection.close()

    yield


# ==============================
# TEMPORARY ADMINISTRATOR ACCOUNT
# ==============================

@pytest.fixture
def test_admin_user(isolated_test_database):

    email = f"qa-admin-{uuid4().hex}@example.com"

    password = "CareIT Fictional Admin Test Password!"

    try:

        user_id = create_user(
            full_name="QA Administrator",
            email=email,
            password=password,
            role="admin"
        )

        yield {
            "user_id": user_id,
            "email": email,
            "password": password,
            "role": "admin"
        }

    finally:

        connection = connect_database()

        try:

            cursor = connection.cursor()

            try:

                cursor.execute(
                    "DELETE FROM users WHERE email = %s",
                    (email,)
                )

                connection.commit()

            finally:

                cursor.close()

        finally:

            connection.close()


# ==============================
# AUTHENTICATED TEST CLIENT
# ==============================

@pytest.fixture
def authenticated_client(
    test_admin_user,
    monkeypatch
):

    from app import app

    # Prevent unexpected external API requests.

    def block_external_request(*args, **kwargs):

        pytest.fail(
            "Unexpected external HTTP request "
            "during authenticated testing."
        )

    monkeypatch.setattr(
        "httpx.Client.send",
        block_external_request
    )

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    with CSRFTestClient(
        app,
        use_cookies=True
    ) as client:

        # Obtain a valid CSRF token.

        csrf_response = client.get(
            "/api/auth/csrf"
        )

        assert csrf_response.status_code == 200

        assert csrf_response.is_json

        csrf_token = csrf_response.get_json()[
            "csrf_token"
        ]

        # Authenticate through the real login endpoint.

        login_response = client.post(
            "/api/auth/login",
            json={
                "email": test_admin_user["email"],
                "password": test_admin_user["password"]
            },
            headers={
                "X-CSRFToken": csrf_token
            }
        )

        assert login_response.status_code == 200, (
            f"Test authentication failed: "
            f"{login_response.status_code}"
        )

        # Verify the authenticated session.

        user_response = client.get(
            "/api/auth/me"
        )

        assert user_response.status_code == 200

        user_data = user_response.get_json()

        assert user_data["user_id"] == (
            test_admin_user["user_id"]
        )

        assert user_data["role"] == "admin"

        # Provide the authenticated client to tests.

        yield client


# ==============================
# TEST TICKET FIXTURE
# ==============================

@pytest.fixture
def test_ticket_payload(isolated_test_database):

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT application_id
                FROM applications
                ORDER BY application_id
                LIMIT 1
                """
            )

            application = cursor.fetchone()

            cursor.execute(
                """
                SELECT department_id
                FROM departments
                ORDER BY department_id
                LIMIT 1
                """
            )

            department = cursor.fetchone()

        finally:
            cursor.close()

    finally:
        connection.close()

    if application is None or department is None:
        pytest.fail(
            "Test reference tables are empty."
        )

    unique_title = f"QA-Test-{uuid4().hex}"

    payload = {
        "title": unique_title,
        "description":
            "Fictional automated integration test.",
        "application_id":
            application["application_id"],
        "department_id":
            department["department_id"],
        "priority": "Medium"
    }

    try:
        yield payload

    finally:

        # Remove only the ticket associated
        # with this specific test.

        connection = connect_database()

        try:
            cursor = connection.cursor()

            try:
                cursor.execute(
                    """
                    DELETE FROM tickets
                    WHERE title = %s
                    """,
                    (unique_title,)
                )

                connection.commit()

            finally:
                cursor.close()

        finally:
            connection.close()



# ==============================
# AUTHENTICATED CRUD CLIENT
# ==============================

@pytest.fixture
def crud_client(authenticated_client):

    return authenticated_client



# ==============================
# ROLE-BASED TEST CLIENT FACTORY
# ==============================

@pytest.fixture
def role_client_factory(
    isolated_test_database,
    monkeypatch
):

    from contextlib import ExitStack
    from app import app
    import httpx

    created_emails = []

    def block_external_request(*args, **kwargs):

        pytest.fail(
            "External HTTP requests are prohibited "
            "during RBAC tests."
        )

    monkeypatch.setattr(
        httpx.Client,
        "send",
        block_external_request
    )

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    with ExitStack() as stack:

        try:

            def create_role_client(role):

                if role not in (
                    "admin",
                    "analyst",
                    "viewer"
                ):

                    raise ValueError(
                        "Invalid test role."
                    )

                email = (
                    f"qa-{role}-{uuid4().hex}"
                    "@example.com"
                )

                password = (
                    "CareIT Fictional RBAC Test Password!"
                )

                user_id = create_user(

                    full_name=f"QA {role.title()}",
                    email=email,
                    password=password,
                    role=role

                )


                created_emails.append(email)

                client = CSRFTestClient(
                    app,
                    use_cookies=True
                )


                # Obtain CSRF token

                csrf_response = client.get(
                    "/api/auth/csrf"
                )

                assert csrf_response.status_code == 200

                csrf_token = csrf_response.get_json()[
                    "csrf_token"
                ]

                # Authenticate using real login endpoint

                login_response = client.post(

                    "/api/auth/login",

                    json={
                        "email": email,
                        "password": password
                    },

                    headers={
                        "X-CSRFToken": csrf_token
                    }

                )

                assert login_response.status_code == 200

                # Verify authenticated identity

                me_response = client.get(
                    "/api/auth/me"
                )

                assert me_response.status_code == 200

                user = me_response.get_json()

                assert user["user_id"] == user_id
                assert user["role"] == role

                return client

            yield create_role_client

        finally:

            # Remove all temporary test accounts

            if created_emails:

                connection = connect_database()

                cursor = connection.cursor()

                try:

                    cursor.executemany(

                        """
                        DELETE FROM users
                        WHERE email = %s
                        """,

                        [
                            (email,)
                            for email in created_emails
                        ]

                    )

                    connection.commit()

                finally:

                    cursor.close()
                    connection.close()


# ==============================
# INDIVIDUAL ROLE CLIENTS
# ==============================

@pytest.fixture
def admin_client(role_client_factory):

    return role_client_factory("admin")


@pytest.fixture
def analyst_client(role_client_factory):

    return role_client_factory("analyst")


@pytest.fixture
def viewer_client(role_client_factory):

    return role_client_factory("viewer")


# ==============================
# PORTFOLIO DEMO TEST FIXTURE
# ==============================

@pytest.fixture
def demo_test_account(
    isolated_test_database,
    monkeypatch
):

    import httpx

    email = (
        f"qa-demo-{uuid4().hex}@example.com"
    )

    password = (
        "CareIT Fictional Demo Test Password!"
    )

    def block_external_request(*args, **kwargs):

        pytest.fail(
            "External HTTP requests are prohibited "
            "during demo tests."
        )

    monkeypatch.setattr(
        httpx.Client,
        "send",
        block_external_request
    )

    user_id = create_user(

        full_name="QA Portfolio Demo",

        email=email,

        password=password,

        role="viewer"

    )

    try:

        monkeypatch.setenv(
            "DEMO_ENABLED",
            "true"
        )

        monkeypatch.setenv(
            "DEMO_USER_ID",
            str(user_id)
        )

        monkeypatch.setenv(
            "DEMO_SESSION_MINUTES",
            "30"
        )

        yield {

            "user_id": user_id,

            "email": email,

            "password": password,

            "role": "viewer"

        }

    finally:

        connection = connect_database()

        cursor = connection.cursor()

        try:

            cursor.execute(

                """
                DELETE FROM users
                WHERE user_id = %s
                """,

                (user_id,)

            )

            connection.commit()

        finally:

            cursor.close()
            connection.close()


# ==============================
# ANONYMOUS DEMO TEST CLIENT
# ==============================

@pytest.fixture
def demo_client(
    demo_test_account,
    monkeypatch
):

    from app import app

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    monkeypatch.setitem(
        app.config,
        "SESSION_COOKIE_SECURE",
        False
    )

    monkeypatch.setitem(
        app.config,
        "SECRET_KEY",
        "fictional-demo-testing-secret-key-only"
    )

    # Ensure the test client does not retain a shared
    # request context across individual requests.

    return app.test_client()


# ==============================
# AUTHENTICATED DEMO CLIENT
# ==============================

@pytest.fixture
def authenticated_demo_client(demo_client):

    csrf_response = demo_client.get(
        "/api/auth/csrf"
    )

    assert csrf_response.status_code == 200

    csrf_token = csrf_response.get_json()[
        "csrf_token"
    ]

    response = demo_client.post(

        "/api/auth/demo",

        headers={
            "X-CSRFToken": csrf_token
        }

    )

    assert response.status_code == 200

    assert response.get_json()["role"] == "viewer"

    assert response.get_json()["is_demo"] is True

    return demo_client


# ==============================
# AUTHENTICATION SECURITY CLIENT
# ==============================

@pytest.fixture
def auth_security_client(
    test_admin_user,
    isolated_test_database,
    monkeypatch
):

    from app import app
    import httpx

    def block_external_request(*args, **kwargs):

        pytest.fail(
            "External HTTP requests are prohibited "
            "during authentication security tests."
        )

    monkeypatch.setattr(
        httpx.Client,
        "send",
        block_external_request
    )

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    monkeypatch.setitem(
        app.config,
        "SECRET_KEY",
        "fictional-auth-security-test-key-only"
    )

    monkeypatch.setitem(
        app.config,
        "SESSION_COOKIE_SECURE",
        False
    )

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "false"
    )

    # Prevent development demo IDs from interfering
    # with temporary test accounts.

    monkeypatch.delenv(
        "DEMO_USER_ID",
        raising=False
    )

    return app.test_client()


# ==============================
# AUTHENTICATED SECURITY CLIENT
# ==============================

@pytest.fixture
def logged_in_security_client(
    auth_security_client,
    test_admin_user
):

    client = auth_security_client

    csrf_response = client.get(
        "/api/auth/csrf"
    )

    assert csrf_response.status_code == 200

    response = client.post(

        "/api/auth/login",

        json={
            "email": test_admin_user["email"],
            "password": test_admin_user["password"]
        },

        headers={
            "X-CSRFToken":
                csrf_response.get_json()["csrf_token"]
        }

    )

    assert response.status_code == 200

    return client
