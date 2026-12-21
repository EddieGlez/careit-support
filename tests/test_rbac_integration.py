
import pytest

from unittest.mock import patch

from database import connect_database


# ==============================
# AUTHENTICATED USER IDENTITY
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst", "viewer"]
)
def test_authenticated_role(
    role,
    role_client_factory
):
    client = role_client_factory(role)
    response = client.get("/api/auth/me")
    assert response.status_code == 200
    assert response.get_json()["role"] == role


# ==============================
# READ-ONLY PAGE ACCESS
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst", "viewer"]
)
@pytest.mark.parametrize(
    "endpoint",
    [
        "/",
        "/tickets",
        "/analytics",
        "/reports"
    ]
)
def test_role_can_access_read_pages(
    role,
    endpoint,
    role_client_factory
):

    client = role_client_factory(role)

    response = client.get(endpoint)

    assert response.status_code == 200


# ==============================
# READ-ONLY API ACCESS
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst", "viewer"]
)
@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/health",
        "/api/tickets",
        "/api/analytics/dashboard",
        "/api/analytics/filters",
        "/api/reports/operational_summary/csv"
    ]
)
def test_role_can_access_read_apis(
    role,
    endpoint,
    role_client_factory
):

    client = role_client_factory(role)

    response = client.get(endpoint)

    assert response.status_code == 200


# ==============================
# NEW TICKET PAGE PERMISSIONS
# ==============================

@pytest.mark.parametrize(
    "role,expected_status",
    [
        ("admin", 200),
        ("analyst", 200),
        ("viewer", 403)
    ]
)
def test_new_ticket_page_permissions(
    role,
    expected_status,
    role_client_factory
):

    client = role_client_factory(role)

    response = client.get("/tickets/new")

    assert response.status_code == expected_status


# ==============================
# VIEWER MUTATION RESTRICTIONS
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
def test_viewer_mutations_denied(
    viewer_client,
    method,
    endpoint
):

    response = viewer_client.open(

        endpoint,

        method=method,

        json={}

    )

    assert response.status_code == 403

    assert response.get_json()["error"] == (
        "Permission denied"
    )


# ==============================
# ANALYST DELETION RESTRICTION
# ==============================

def test_analyst_cannot_delete_ticket(
    analyst_client
):

    response = analyst_client.delete(
        "/api/tickets/1"
    )

    assert response.status_code == 403

    assert response.get_json()["error"] == (
        "Permission denied"
    )


# ==============================
# CREATE TICKET PERMISSIONS
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst"]
)
def test_authorized_role_can_create_ticket(
    role,
    role_client_factory,
    test_ticket_payload
):

    client = role_client_factory(role)

    response = client.post(

        "/api/tickets",

        json=test_ticket_payload

    )

    assert response.status_code == 201


# ==============================
# TEMPORARY TICKET FIXTURE
# ==============================

@pytest.fixture
def rbac_ticket(
    admin_client,
    test_ticket_payload
):

    response = admin_client.post(

        "/api/tickets",

        json=test_ticket_payload

    )

    assert response.status_code == 201

    # Retrieve the created ticket using its unique title

    connection = connect_database()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(

            """
            SELECT ticket_id
            FROM tickets
            WHERE title = %s
            """,

            (test_ticket_payload["title"],)

        )

        ticket = cursor.fetchone()

        assert ticket is not None

        return ticket["ticket_id"]

    finally:

        cursor.close()
        connection.close()


# ==============================
# UPDATE TICKET PERMISSIONS
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst"]
)
def test_authorized_role_can_update_ticket(
    role,
    role_client_factory,
    rbac_ticket
):

    client = role_client_factory(role)

    response = client.put(

        f"/api/tickets/{rbac_ticket}",

        json={

            "priority": "High",

            "status": "In Progress",

            "resolution_notes":
                "Fictional RBAC integration test."

        }

    )

    assert response.status_code == 200

    # Verify the actual database update

    connection = connect_database()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(

            """
            SELECT priority, status, resolution_notes
            FROM tickets
            WHERE ticket_id = %s
            """,

            (rbac_ticket,)

        )

        ticket = cursor.fetchone()

        assert ticket is not None

        assert ticket["priority"] == "High"

        assert ticket["status"] == "In Progress"

        assert ticket["resolution_notes"] == (
            "Fictional RBAC integration test."
        )

    finally:

        cursor.close()
        connection.close()


# ==============================
# ADMINISTRATOR DELETION
# ==============================

def test_admin_can_delete_ticket(
    admin_client,
    rbac_ticket
):

    response = admin_client.delete(

        f"/api/tickets/{rbac_ticket}"

    )

    assert response.status_code == 200

    connection = connect_database()

    cursor = connection.cursor()

    try:

        cursor.execute(

            """
            SELECT COUNT(*)
            FROM tickets
            WHERE ticket_id = %s
            """,

            (rbac_ticket,)

        )

        assert cursor.fetchone()[0] == 0

    finally:

        cursor.close()
        connection.close()


# ==============================
# VIEWER TICKET DETAILS
# ==============================

def test_viewer_can_read_ticket_details(
    role_client_factory,
    rbac_ticket
):

    client = role_client_factory("viewer")

    response = client.get(

        f"/api/tickets/{rbac_ticket}"

    )

    assert response.status_code == 200


# ==============================
# VIEWER CANNOT MODIFY DATABASE
# ==============================

def test_viewer_update_preserves_ticket(
    role_client_factory,
    rbac_ticket
):

    client = role_client_factory("viewer")

    connection = connect_database()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(

            """
            SELECT priority, status, resolution_notes
            FROM tickets
            WHERE ticket_id = %s
            """,

            (rbac_ticket,)

        )

        before = cursor.fetchone()

        assert before is not None

    finally:

        cursor.close()
        connection.close()

    response = client.put(

        f"/api/tickets/{rbac_ticket}",

        json={

            "priority": "Critical",

            "status": "Closed",

            "resolution_notes":
                "Unauthorized modification attempt."

        }

    )

    assert response.status_code == 403

    # Open a new connection to verify persisted data

    connection = connect_database()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(

            """
            SELECT priority, status, resolution_notes
            FROM tickets
            WHERE ticket_id = %s
            """,

            (rbac_ticket,)

        )

        after = cursor.fetchone()

        assert after == before

    finally:

        cursor.close()
        connection.close()


# ==============================
# UNAUTHORIZED DELETION
# ==============================

@pytest.mark.parametrize(
    "role",
    ["analyst", "viewer"]
)
def test_denied_delete_preserves_ticket(
    role,
    role_client_factory,
    rbac_ticket
):

    client = role_client_factory(role)

    response = client.delete(

        f"/api/tickets/{rbac_ticket}"

    )

    assert response.status_code == 403

    connection = connect_database()

    cursor = connection.cursor()

    try:

        cursor.execute(

            """
            SELECT COUNT(*)
            FROM tickets
            WHERE ticket_id = %s
            """,

            (rbac_ticket,)

        )

        assert cursor.fetchone()[0] == 1

    finally:

        cursor.close()
        connection.close()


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
def test_viewer_cannot_invoke_ai_service(
    viewer_client,
    endpoint,
    service_name
):

    with patch(service_name) as mock_service:

        response = viewer_client.post(

            endpoint,

            json={}

        )

        assert response.status_code == 403

        mock_service.assert_not_called()


# ==============================
# AUTHORIZED AI ENDPOINT ACCESS
# ==============================

@pytest.mark.parametrize(
    "role",
    ["admin", "analyst"]
)
def test_authorized_role_reaches_ai_validation(
    role,
    role_client_factory
):

    client = role_client_factory(role)

    with patch("app.analyze_ticket") as mock_service:

        response = client.post(

            "/api/ai/analyze",

            json={}

        )

        # Authorized request reaches input validation

        assert response.status_code == 400

        mock_service.assert_not_called()


# ==============================
# FRONTEND NAVIGATION PERMISSIONS
# ==============================

@pytest.mark.parametrize(
    "role,can_create",
    [
        ("admin", True),
        ("analyst", True),
        ("viewer", False)
    ]
)
def test_new_ticket_navigation_visibility(
    role,
    can_create,
    role_client_factory
):

    client = role_client_factory(role)

    response = client.get("/tickets")

    assert response.status_code == 200

    assert (
        b'href="/tickets/new"' in response.data
    ) is can_create


# ==============================
# TICKET DETAIL CONTROL VISIBILITY
# ==============================

@pytest.mark.parametrize(
    "role,can_edit,can_delete,can_generate_ai",
    [
        ("admin", True, True, True),
        ("analyst", True, False, True),
        ("viewer", False, False, False)
    ]
)
def test_ticket_detail_control_visibility(
    role,
    can_edit,
    can_delete,
    can_generate_ai,
    role_client_factory,
    rbac_ticket
):

    client = role_client_factory(role)

    response = client.get(

        f"/tickets/{rbac_ticket}"

    )

    assert response.status_code == 200

    assert (
        b'id="saveButton"' in response.data
    ) is can_edit

    assert (
        b'id="confirmDeleteButton"' in response.data
    ) is can_delete

    assert (
        b'id="deleteTicketModal"' in response.data
    ) is can_delete

    assert (
        b'id="analyzeButton"' in response.data
    ) is can_generate_ai


# ==============================
# AI INSIGHTS BUTTON VISIBILITY
# ==============================

@pytest.mark.parametrize(
    "role,can_generate_ai",
    [
        ("admin", True),
        ("analyst", True),
        ("viewer", False)
    ]
)
def test_ai_insights_button_visibility(
    role,
    can_generate_ai,
    role_client_factory
):

    client = role_client_factory(role)

    response = client.get("/analytics")

    assert response.status_code == 200

    assert (
        b'id="generateInsightsButton"' in response.data
    ) is can_generate_ai
