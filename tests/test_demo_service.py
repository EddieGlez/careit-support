
import time

import pytest

from demo_service import (
    is_demo_enabled,
    get_demo_user_id,
    get_demo_session_minutes,
    create_demo_expiration,
    is_valid_demo_session,
    is_reserved_demo_account
)


pytestmark = pytest.mark.unit


# ==============================
# DEMO ENABLE SWITCH
# ==============================

@pytest.mark.parametrize(
    "value,expected",
    [
        ("true", True),
        ("TRUE", True),
        (" true ", True),
        ("false", False),
        ("", False),
        ("yes", False),
        ("1", False)
    ]
)
def test_demo_enabled(
    monkeypatch,
    value,
    expected
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        value
    )

    assert is_demo_enabled() is expected


def test_demo_disabled_by_default(monkeypatch):

    monkeypatch.delenv(
        "DEMO_ENABLED",
        raising=False
    )

    assert is_demo_enabled() is False


# ==============================
# DEMO USER ID VALIDATION
# ==============================

@pytest.mark.parametrize(
    "value,expected",
    [
        ("1", 1),
        ("25", 25),
        ("0", None),
        ("-1", None),
        ("invalid", None),
        ("", None),
        ("1.5", None)
    ]
)
def test_demo_user_id(
    monkeypatch,
    value,
    expected
):

    monkeypatch.setenv(
        "DEMO_USER_ID",
        value
    )

    assert get_demo_user_id() == expected


# ==============================
# SESSION DURATION VALIDATION
# ==============================

@pytest.mark.parametrize(
    "value,expected",
    [
        ("1", 1),
        ("15", 15),
        ("30", 30),
        ("0", 30),
        ("-1", 30),
        ("31", 30),
        ("invalid", 30),
        ("", 30)
    ]
)
def test_demo_session_duration(
    monkeypatch,
    value,
    expected
):

    monkeypatch.setenv(
        "DEMO_SESSION_MINUTES",
        value
    )

    assert get_demo_session_minutes() == expected


def test_demo_expiration_timestamp(
    monkeypatch
):

    monkeypatch.setenv(
        "DEMO_SESSION_MINUTES",
        "15"
    )

    monkeypatch.setattr(
        "demo_service.time.time",
        lambda: 1000
    )

    assert create_demo_expiration() == 1900


# ==============================
# DEMO SESSION VALIDATION
# ==============================

@pytest.mark.parametrize(
    "user_id,role,expiration,expected",
    [
        (10, "viewer", 2000, True),
        (11, "viewer", 2000, False),
        (10, "admin", 2000, False),
        (10, "analyst", 2000, False),
        (10, "viewer", 999, False),
        (10, "viewer", 1000, False),
        (10, "viewer", None, False),
        (10, "viewer", "2000", False),
        ("10", "viewer", 2000, False),
        (True, "viewer", 2000, False)
    ]
)
def test_demo_session_validation(
    monkeypatch,
    user_id,
    role,
    expiration,
    expected
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "true"
    )

    monkeypatch.setenv(
        "DEMO_USER_ID",
        "10"
    )

    monkeypatch.setattr(
        "demo_service.time.time",
        lambda: 1000
    )

    assert is_valid_demo_session(
        user_id,
        role,
        expiration
    ) is expected


def test_disabled_demo_rejects_session(
    monkeypatch
):

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "false"
    )

    monkeypatch.setenv(
        "DEMO_USER_ID",
        "10"
    )

    assert is_valid_demo_session(

        10,

        "viewer",

        int(time.time()) + 1800

    ) is False


# ==============================
# RESERVED DEMO ACCOUNT
# ==============================

@pytest.mark.parametrize(
    "user_id,expected",
    [
        (10, True),
        (11, False),
        ("10", False),
        (None, False),
        (True, False)
    ]
)
def test_reserved_demo_account(
    monkeypatch,
    user_id,
    expected
):

    monkeypatch.setenv(
        "DEMO_USER_ID",
        "10"
    )

    monkeypatch.setenv(
        "DEMO_ENABLED",
        "false"
    )

    assert is_reserved_demo_account(
        user_id
    ) is expected
