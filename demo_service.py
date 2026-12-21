
import os
import time

from auth_service import get_user_by_id


# ==============================
# DEMO CONFIGURATION
# ==============================

def is_demo_enabled():

    return (
        os.getenv("DEMO_ENABLED", "false")
        .strip()
        .lower() == "true"
    )


def get_demo_user_id():

    try:

        user_id = int(
            os.getenv("DEMO_USER_ID", "")
        )

        return user_id if user_id > 0 else None

    except (ValueError, TypeError):

        return None


def get_demo_session_minutes():

    try:

        minutes = int(
            os.getenv("DEMO_SESSION_MINUTES", "30")
        )

        if 1 <= minutes <= 30:

            return minutes

    except (ValueError, TypeError):

        pass

    return 30


# ==============================
# RETRIEVE DEMO ACCOUNT
# ==============================

def get_demo_user():

    if not is_demo_enabled():

        return None

    user_id = get_demo_user_id()

    if user_id is None:

        return None

    user = get_user_by_id(user_id)

    if not user:

        return None

    if not user["is_active"]:

        return None

    if user["role"] != "viewer":

        return None

    return user


# ==============================
# DEMO SESSION EXPIRATION
# ==============================

def create_demo_expiration():

    return int(time.time()) + (
        get_demo_session_minutes() * 60
    )


def is_valid_demo_session(
    user_id,
    role,
    expires_at
):

    if not is_demo_enabled():

        return False

    if type(user_id) is not int:

        return False

    if user_id != get_demo_user_id():

        return False

    if role != "viewer":

        return False

    if type(expires_at) is not int:

        return False

    return expires_at > time.time()


# ==============================
# RESERVED DEMO ACCOUNT
# ==============================

def is_reserved_demo_account(user_id):

    configured_id = get_demo_user_id()

    return (
        configured_id is not None
        and type(user_id) is int
        and user_id == configured_id
    )
