
import pytest

from authorization import has_permission


pytestmark = pytest.mark.unit


# ==============================
# ROLE PERMISSION MATRIX
# ==============================

@pytest.mark.parametrize(
    "role,permission,expected",
    [
        ("admin", "tickets.view", True),
        ("admin", "tickets.create", True),
        ("admin", "tickets.update", True),
        ("admin", "tickets.delete", True),
        ("admin", "analytics.view", True),
        ("admin", "reports.download", True),
        ("admin", "ai.generate", True),

        ("analyst", "tickets.view", True),
        ("analyst", "tickets.create", True),
        ("analyst", "tickets.update", True),
        ("analyst", "tickets.delete", False),
        ("analyst", "analytics.view", True),
        ("analyst", "reports.download", True),
        ("analyst", "ai.generate", True),

        ("viewer", "tickets.view", True),
        ("viewer", "tickets.create", False),
        ("viewer", "tickets.update", False),
        ("viewer", "tickets.delete", False),
        ("viewer", "analytics.view", True),
        ("viewer", "reports.download", True),
        ("viewer", "ai.generate", False)
    ]
)
def test_role_permissions(
    role,
    permission,
    expected
):

    assert has_permission(
        role,
        permission
    ) is expected


# ==============================
# INVALID ROLES
# ==============================

@pytest.mark.parametrize(
    "role",
    [
        "superadmin",
        "manager",
        "ADMIN",
        "",
        None,
        123,
        [],
        {}
    ]
)
def test_invalid_role_denied(role):

    assert has_permission(
        role,
        "tickets.delete"
    ) is False


# ==============================
# INVALID PERMISSIONS
# ==============================

@pytest.mark.parametrize(
    "permission",
    [
        "unknown.permission",
        "users.manage",
        "",
        None,
        123,
        [],
        {}
    ]
)
def test_invalid_permission_denied(permission):

    assert has_permission(
        "admin",
        permission
    ) is False
