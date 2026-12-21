
import pytest

from uuid import uuid4

from database import connect_database

from auth_service import (
    normalize_email,
    create_user,
    get_user_by_id,
    get_user_by_email,
    authenticate_user
)


pytestmark = pytest.mark.integration


TEST_PASSWORD = "CareIT Fictional Auth Password!"


# ==============================
# ISOLATED USER FIXTURE
# ==============================

@pytest.fixture
def test_user(isolated_test_database):

    email = f"qa-{uuid4().hex}@example.com"

    try:

        user_id = create_user(
            full_name="QA Test User",
            email=email,
            password=TEST_PASSWORD,
            role="analyst"
        )

        yield {
            "user_id": user_id,
            "email": email,
            "password": TEST_PASSWORD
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
# EMAIL VALIDATION
# ==============================

@pytest.mark.parametrize(
    "email,expected",
    [
        (
            "ADMIN@EXAMPLE.COM",
            "admin@example.com"
        ),
        (
            " analyst@example.com ",
            "analyst@example.com"
        ),
        (
            "Viewer@Example.com",
            "viewer@example.com"
        )
    ]
)
def test_normalize_email(email, expected):

    assert normalize_email(email) == expected


@pytest.mark.parametrize(
    "email",
    [
        None,
        12345,
        [],
        "",
        " ",
        "invalid-email",
        "missing-domain@",
        "@example.com",
        "name@example",
        "a b@example.com"
    ]
)
def test_invalid_email(email):

    with pytest.raises(ValueError):

        normalize_email(email)


# ==============================
# USER CREATION
# ==============================

def test_create_user(test_user):

    user = get_user_by_id(
        test_user["user_id"]
    )

    assert user is not None

    assert user["full_name"] == "QA Test User"

    assert user["email"] == test_user["email"]

    assert user["role"] == "analyst"

    assert bool(user["is_active"]) is True

    assert user["last_login_at"] is None


def test_password_hash_storage(test_user):

    user = get_user_by_email(
        test_user["email"]
    )

    assert user["password_hash"] != TEST_PASSWORD

    assert user["password_hash"].startswith(
        "scrypt:"
    )


def test_safe_user_retrieval(test_user):

    user = get_user_by_id(
        test_user["user_id"]
    )

    assert "password_hash" not in user


def test_duplicate_email_rejected(test_user):

    with pytest.raises(
        ValueError,
        match="already exists"
    ):

        create_user(
            full_name="Duplicate User",
            email=test_user["email"].upper(),
            password=TEST_PASSWORD
        )


# ==============================
# USER RETRIEVAL
# ==============================

def test_get_user_by_email(test_user):

    user = get_user_by_email(
        test_user["email"].upper()
    )

    assert user is not None

    assert user["user_id"] == (
        test_user["user_id"]
    )


def test_nonexistent_user_id(
    isolated_test_database
):

    assert get_user_by_id(
        2147483647
    ) is None


def test_nonexistent_email(
    isolated_test_database
):

    email = f"missing-{uuid4().hex}@example.com"

    assert get_user_by_email(email) is None


# ==============================
# AUTHENTICATION
# ==============================

def test_successful_authentication(test_user):

    user = authenticate_user(
        test_user["email"],
        test_user["password"]
    )

    assert user is not None

    assert user["user_id"] == (
        test_user["user_id"]
    )

    assert user["role"] == "analyst"

    assert "password_hash" not in user

    assert user["last_login_at"] is not None


def test_incorrect_password(test_user):

    user = authenticate_user(
        test_user["email"],
        "Incorrect Password!"
    )

    assert user is None

    stored_user = get_user_by_id(
        test_user["user_id"]
    )

    assert stored_user["last_login_at"] is None


def test_authenticate_nonexistent_user(
    isolated_test_database
):

    email = f"missing-{uuid4().hex}@example.com"

    user = authenticate_user(
        email,
        TEST_PASSWORD
    )

    assert user is None


def test_authenticate_disabled_user(test_user):

    connection = connect_database()

    try:

        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                UPDATE users
                SET is_active = FALSE
                WHERE user_id = %s
                """,
                (test_user["user_id"],)
            )

            connection.commit()

        finally:

            cursor.close()

    finally:

        connection.close()

    user = authenticate_user(
        test_user["email"],
        TEST_PASSWORD
    )

    assert user is None

    stored_user = get_user_by_id(
        test_user["user_id"]
    )

    assert stored_user["last_login_at"] is None


# ==============================
# INVALID ACCOUNT INFORMATION
# ==============================

@pytest.mark.parametrize(
    "role",
    [
        "superadmin",
        "manager",
        "",
        None
    ]
)
def test_invalid_role(role):

    with pytest.raises(
        ValueError,
        match="Invalid user role"
    ):

        create_user(
            full_name="QA User",
            email="qa@example.com",
            password=TEST_PASSWORD,
            role=role
        )


@pytest.mark.parametrize(
    "full_name",
    [
        None,
        "",
        "   ",
        "A" * 101
    ]
)
def test_invalid_full_name(full_name):

    with pytest.raises(ValueError):

        create_user(
            full_name=full_name,
            email="qa@example.com",
            password=TEST_PASSWORD
        )
