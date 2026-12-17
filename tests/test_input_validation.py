
import pytest

from database import connect_database


pytestmark = pytest.mark.integration


# ==============================
# DATABASE VERIFICATION HELPER
# ==============================

def count_test_tickets():

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT COUNT(*) FROM tickets"
            )

            return cursor.fetchone()[0]

        finally:
            cursor.close()

    finally:
        connection.close()


# ==============================
# REQUIRED FIELD VALIDATION
# ==============================

@pytest.mark.parametrize(
    "missing_field",
    [
        "title",
        "description",
        "application_id",
        "department_id"
    ]
)
def test_missing_required_field(
    crud_client,
    test_ticket_payload,
    missing_field
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload.pop(missing_field)

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("title", ""),
        ("description", ""),
        ("title", "   "),
        ("description", "   ")
    ]
)
def test_empty_required_field(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count



# ==============================
# INVALID PRIORITY VALIDATION
# ==============================

@pytest.mark.parametrize(
    "invalid_priority",
    [
        "Urgent",
        "Emergency",
        "critical",
        "Unknown",
        ""
    ]
)
def test_invalid_create_priority(
    crud_client,
    test_ticket_payload,
    invalid_priority
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload["priority"] = invalid_priority

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# VALIDATION TEST TICKET
# ==============================

@pytest.fixture
def validation_ticket(
    crud_client,
    test_ticket_payload
):

    response = crud_client.post(
        "/api/tickets",
        json=test_ticket_payload
    )

    assert response.status_code == 201, (
        response.get_data(as_text=True)
    )

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT *
                FROM tickets
                WHERE title = %s
                """,
                (test_ticket_payload["title"],)
            )

            ticket = cursor.fetchone()

            assert ticket is not None

            return ticket

        finally:
            cursor.close()

    finally:
        connection.close()


def get_validation_ticket(ticket_id):

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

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
# INVALID UPDATE PRIORITIES
# ==============================

@pytest.mark.parametrize(
    "invalid_priority",
    [
        "Urgent",
        "Emergency",
        "critical",
        "Unknown",
        ""
    ]
)
def test_invalid_update_priority(
    crud_client,
    validation_ticket,
    invalid_priority
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": invalid_priority,
            "status": "In Progress",
            "resolution_notes": "Testing validation."
        }
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket


# ==============================
# INVALID STATUS VALIDATION
# ==============================

@pytest.mark.parametrize(
    "invalid_status",
    [
        "Pending",
        "Cancelled",
        "Completed",
        "resolved",
        "Unknown",
        ""
    ]
)
def test_invalid_update_status(
    crud_client,
    validation_ticket,
    invalid_status
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": invalid_status,
            "resolution_notes": "Testing validation."
        }
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket


# ==============================
# RESOLUTION NOTES VALIDATION
# ==============================

@pytest.mark.parametrize(
    "status,notes",
    [
        ("Resolved", ""),
        ("Resolved", "   "),
        ("Closed", ""),
        ("Closed", "   ")
    ]
)
def test_resolution_requires_notes(
    crud_client,
    validation_ticket,
    status,
    notes
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": status,
            "resolution_notes": notes
        }
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket

    assert updated["resolved_at"] is None


# ==============================
# APPLICATION ID VALIDATION
# ==============================

@pytest.mark.parametrize(
    "invalid_application_id",
    [
        0,
        -1,
        2147483647,
        None
    ]
)
def test_invalid_application_id(
    crud_client,
    test_ticket_payload,
    invalid_application_id
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload["application_id"] = (
        invalid_application_id
    )

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# DEPARTMENT ID VALIDATION
# ==============================

@pytest.mark.parametrize(
    "invalid_department_id",
    [
        0,
        -1,
        2147483647,
        None
    ]
)
def test_invalid_department_id(
    crud_client,
    test_ticket_payload,
    invalid_department_id
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload["department_id"] = (
        invalid_department_id
    )

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count



# ==============================
# INVALID TEXT DATA TYPES
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("title", 12345),
        ("title", True),
        ("title", None),
        ("title", ["Invalid title"]),
        ("title", {"value": "Invalid title"}),

        ("description", 12345),
        ("description", False),
        ("description", None),
        ("description", ["Invalid description"]),
        ("description", {"value": "Invalid description"})
    ]
)
def test_invalid_text_data_types(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# INVALID REFERENCE DATA TYPES
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("application_id", "abc"),
        ("application_id", True),
        ("application_id", 1.5),
        ("application_id", [1]),
        ("application_id", {"id": 1}),

        ("department_id", "abc"),
        ("department_id", True),
        ("department_id", 1.5),
        ("department_id", [1]),
        ("department_id", {"id": 1})
    ]
)
def test_invalid_reference_data_types(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# INVALID PRIORITY DATA TYPES
# ==============================

@pytest.mark.parametrize(
    "invalid_priority",
    [
        123,
        True,
        None,
        ["High"],
        {"value": "High"}
    ]
)
def test_invalid_priority_data_type(
    crud_client,
    test_ticket_payload,
    invalid_priority
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload["priority"] = invalid_priority

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# INVALID UPDATE DATA TYPES
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("priority", 123),
        ("priority", None),
        ("priority", ["High"]),
        ("priority", {"value": "High"}),

        ("status", 123),
        ("status", None),
        ("status", ["Resolved"]),
        ("status", {"value": "Resolved"}),

        ("resolution_notes", 123),
        ("resolution_notes", True),
        ("resolution_notes", None),
        ("resolution_notes", ["Example"]),
        ("resolution_notes", {"value": "Example"})
    ]
)
def test_invalid_update_data_types(
    crud_client,
    validation_ticket,
    field,
    invalid_value
):

    ticket_id = validation_ticket["ticket_id"]

    payload = {
        "priority": "High",
        "status": "In Progress",
        "resolution_notes": "Testing data types."
    }

    payload[field] = invalid_value

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket


# ==============================
# INPUT LENGTH VALIDATION
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("title", "A" * 256),
        ("title", "A" * 1000),
        ("description", "A" * 5001),
        ("description", "A" * 10000)
    ]
)
def test_excessive_input_length(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# RESOLUTION NOTES LENGTH
# ==============================

@pytest.mark.parametrize(
    "notes_length",
    [
        5001,
        10000
    ]
)
def test_excessive_resolution_notes(
    crud_client,
    validation_ticket,
    notes_length
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Resolved",
            "resolution_notes": "A" * notes_length
        }
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket


# ==============================
# WHITESPACE NORMALIZATION
# ==============================

def test_create_ticket_trims_whitespace(
    crud_client,
    test_ticket_payload
):

    payload = test_ticket_payload.copy()

    original_title = payload["title"]

    original_description = payload["description"]

    payload["title"] = (
        f"   {original_title}   "
    )

    payload["description"] = (
        f"   {original_description}   "
    )

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 201, (
        response.get_data(as_text=True)
    )

    connection = connect_database()

    try:
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT *
                FROM tickets
                WHERE TRIM(title) = %s
                """,
                (original_title,)
            )

            ticket = cursor.fetchone()

            assert ticket is not None

            assert ticket["title"] == original_title

            assert ticket["description"] == (
                original_description
            )

        finally:
            cursor.close()

    finally:
        connection.close()


def test_resolution_notes_trim_whitespace(
    crud_client,
    validation_ticket
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": "Resolved",
            "resolution_notes":
                "   Issue resolved successfully.   "
        }
    )

    assert response.status_code == 200, (
        response.get_data(as_text=True)
    )

    updated = get_validation_ticket(ticket_id)

    assert updated["resolution_notes"] == (
        "Issue resolved successfully."
    )

    assert updated["status"] == "Resolved"

    assert updated["resolved_at"] is not None


# ==============================
# WHITESPACE-ONLY INPUT
# ==============================

@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("title", "\t\t"),
        ("title", "\n\n"),
        ("title", " \t\n "),
        ("description", "\t\t"),
        ("description", "\n\n"),
        ("description", " \t\n ")
    ]
)
def test_whitespace_only_input(
    crud_client,
    test_ticket_payload,
    field,
    invalid_value
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload[field] = invalid_value

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert count_test_tickets() == initial_count


# ==============================
# MALFORMED JSON REQUESTS
# ==============================

@pytest.mark.parametrize(
    "request_body,content_type",
    [
        ("", "application/json"),
        ('{"title":', "application/json"),
        ('{"title": "Example",}', "application/json"),
        ("[]", "application/json"),
        ("null", "application/json"),
        ('"Example"', "application/json"),
        ("123", "application/json"),
        ("true", "application/json"),
        ("Not JSON", "text/plain")
    ]
)
def test_malformed_create_request(
    crud_client,
    request_body,
    content_type
):

    initial_count = count_test_tickets()

    response = crud_client.post(
        "/api/tickets",
        data=request_body,
        content_type=content_type
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert response.is_json

    assert "error" in response.get_json()

    assert count_test_tickets() == initial_count


# ==============================
# MALFORMED UPDATE REQUESTS
# ==============================

@pytest.mark.parametrize(
    "request_body,content_type",
    [
        ("", "application/json"),
        ('{"status":', "application/json"),
        ('{"status": "Resolved",}', "application/json"),
        ("[]", "application/json"),
        ("null", "application/json"),
        ('"Example"', "application/json"),
        ("123", "application/json"),
        ("true", "application/json"),
        ("Not JSON", "text/plain")
    ]
)
def test_malformed_update_request(
    crud_client,
    validation_ticket,
    request_body,
    content_type
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        data=request_body,
        content_type=content_type
    )

    assert response.status_code == 400, (
        response.get_data(as_text=True)
    )

    assert response.is_json

    assert "error" in response.get_json()

    updated = get_validation_ticket(ticket_id)

    assert updated == validation_ticket


# ==============================
# SQL INPUT SAFETY
# ==============================

@pytest.mark.parametrize(
    "special_text",
    [
        "O'Reilly application error",
        'Application "connection" issue',
        "Unexpected SQL keyword: SELECT",
        "Unexpected SQL keyword: UPDATE",
        "' OR '1'='1"
    ]
)
def test_sql_special_characters(
    crud_client,
    test_ticket_payload,
    special_text
):

    initial_count = count_test_tickets()

    payload = test_ticket_payload.copy()

    payload["description"] = special_text

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 201, (
        response.get_data(as_text=True)
    )

    ticket_id = response.get_json()["ticket_id"]

    ticket = get_validation_ticket(ticket_id)

    assert ticket is not None

    assert ticket["description"] == special_text

    assert count_test_tickets() == initial_count + 1


# ==============================
# SQL SEARCH INPUT SAFETY
# ==============================

@pytest.mark.parametrize(
    "search_value",
    [
        "'",
        '"',
        "' OR '1'='1",
        "SELECT * FROM tickets"
    ]
)
def test_sql_search_input(
    crud_client,
    validation_ticket,
    search_value
):

    initial_count = count_test_tickets()

    response = crud_client.get(
        "/api/tickets",
        query_string={
            "search": search_value
        }
    )

    assert response.status_code == 200

    assert response.is_json

    data = response.get_json()

    assert isinstance(data["tickets"], list)

    assert data["tickets"] == []

    assert count_test_tickets() == initial_count

    assert get_validation_ticket(
        validation_ticket["ticket_id"]
    ) == validation_ticket


# ==============================
# HTML CONTENT STORAGE
# ==============================

@pytest.mark.parametrize(
    "html_content",
    [
        "<b>Application error</b>",
        "<script>/* QA marker */</script>",
        "<div>Connection failed</div>",
        "<h1>System unavailable</h1>",
        "Error: 5 < 10 & 10 > 5"
    ]
)
def test_html_content_storage(
    crud_client,
    test_ticket_payload,
    html_content
):

    payload = test_ticket_payload.copy()

    payload["description"] = html_content

    response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert response.status_code == 201

    ticket_id = response.get_json()["ticket_id"]

    ticket = get_validation_ticket(ticket_id)

    assert ticket is not None

    assert ticket["description"] == html_content

    api_response = crud_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert api_response.status_code == 200

    assert api_response.get_json()[
        "description"
    ] == html_content


# ==============================
# HTML OUTPUT ESCAPING
# ==============================

def test_ticket_details_escapes_html(
    crud_client,
    test_ticket_payload
):

    html_content = (
        "<script>/* QA-ESCAPE-MARKER */</script>"
    )

    payload = test_ticket_payload.copy()

    payload["description"] = html_content

    create_response = crud_client.post(
        "/api/tickets",
        json=payload
    )

    assert create_response.status_code == 201

    ticket_id = create_response.get_json()[
        "ticket_id"
    ]

    response = crud_client.get(
        f"/tickets/{ticket_id}"
    )

    assert response.status_code == 200

    page_html = response.get_data(as_text=True)

    assert html_content not in page_html

    assert (
        "&lt;script&gt;/* QA-ESCAPE-MARKER */"
        "&lt;/script&gt;"
    ) in page_html


# ==============================
# RESOLUTION TIMESTAMP HELPER
# ==============================

def set_historical_resolution_timestamp(ticket_id):

    connection = connect_database()

    try:
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE tickets
                SET created_at = NOW() - INTERVAL 2 DAY,
                    resolved_at = NOW() - INTERVAL 1 DAY
                WHERE ticket_id = %s
                """,
                (ticket_id,)
            )

            connection.commit()

        finally:
            cursor.close()

    finally:
        connection.close()

    ticket = get_validation_ticket(ticket_id)

    return ticket["resolved_at"]



# ==============================
# RESOLUTION TIMESTAMP PRESERVATION
# ==============================

@pytest.mark.parametrize(
    "target_status",
    [
        "Resolved",
        "Closed"
    ]
)
def test_preserve_resolution_timestamp(
    crud_client,
    validation_ticket,
    target_status
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Resolved",
            "resolution_notes": "Original resolution."
        }
    )

    assert response.status_code == 200

    original_timestamp = (
        set_historical_resolution_timestamp(ticket_id)
    )

    assert original_timestamp is not None

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "Medium",
            "status": target_status,
            "resolution_notes": "Updated resolution notes."
        }
    )

    assert response.status_code == 200

    updated = get_validation_ticket(ticket_id)

    assert updated["status"] == target_status

    assert updated["resolved_at"] == (
        original_timestamp
    )

    assert updated["resolution_notes"] == (
        "Updated resolution notes."
    )


# ==============================
# REOPENED INCIDENT TIMESTAMPS
# ==============================

@pytest.mark.parametrize(
    "initial_status,target_status",
    [
        ("Resolved", "Open"),
        ("Resolved", "In Progress"),
        ("Closed", "Open"),
        ("Closed", "In Progress")
    ]
)
def test_reopened_ticket_clears_timestamp(
    crud_client,
    validation_ticket,
    initial_status,
    target_status
):

    ticket_id = validation_ticket["ticket_id"]

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": initial_status,
            "resolution_notes": "Issue initially resolved."
        }
    )

    assert response.status_code == 200

    ticket = get_validation_ticket(ticket_id)

    assert ticket["resolved_at"] is not None

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": target_status,
            "resolution_notes": "Issue has returned."
        }
    )

    assert response.status_code == 200

    updated = get_validation_ticket(ticket_id)

    assert updated["status"] == target_status

    assert updated["resolved_at"] is None


# ==============================
# SECOND RESOLUTION TIMESTAMP
# ==============================

def test_reopened_ticket_gets_new_resolution_timestamp(
    crud_client,
    validation_ticket
):

    ticket_id = validation_ticket["ticket_id"]

    # First resolution

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Resolved",
            "resolution_notes": "First resolution."
        }
    )

    assert response.status_code == 200

    original_timestamp = (
        set_historical_resolution_timestamp(ticket_id)
    )

    assert original_timestamp is not None

    # Reopen the ticket

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "In Progress",
            "resolution_notes": "Issue returned."
        }
    )

    assert response.status_code == 200

    reopened = get_validation_ticket(ticket_id)

    assert reopened["resolved_at"] is None

    # Resolve the ticket again

    response = crud_client.put(
        f"/api/tickets/{ticket_id}",
        json={
            "priority": "High",
            "status": "Resolved",
            "resolution_notes": "Second resolution."
        }
    )

    assert response.status_code == 200

    updated = get_validation_ticket(ticket_id)

    assert updated["status"] == "Resolved"

    assert updated["resolved_at"] is not None

    assert updated["resolved_at"] > original_timestamp

    assert updated["resolved_at"] >= (
        updated["created_at"]
    )
