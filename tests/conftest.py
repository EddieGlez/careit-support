import pandas as pd
import pytest

from pathlib import Path
from uuid import uuid4
from dotenv import dotenv_values
from database import connect_database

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
# ISOLATED FLASK TEST CLIENT
# ==============================

@pytest.fixture
def crud_client(
    isolated_test_database,
    monkeypatch
):

    from app import app

    def block_external_request(*args, **kwargs):

        pytest.fail(
            "Unexpected external HTTP request "
            "during CRUD testing."
        )

    # Block external HTTPX requests

    monkeypatch.setattr(
        "httpx.Client.send",
        block_external_request
    )

    # Enable Flask testing mode

    monkeypatch.setitem(
        app.config,
        "TESTING",
        True
    )

    with app.test_client() as client:

        yield client
