
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# ==============================
# PASSWORD SECURITY RULES
# ==============================

MIN_PASSWORD_LENGTH = 15

MAX_PASSWORD_LENGTH = 128

PASSWORD_HASH_METHOD = "scrypt"


# ==============================
# PASSWORD VALIDATION
# ==============================

def validate_password(password):

    if not isinstance(password, str):
        raise ValueError(
            "Password must be text."
        )

    if not password.strip():
        raise ValueError(
            "Password cannot be empty."
        )

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Password cannot exceed "
            f"{MAX_PASSWORD_LENGTH} characters."
        )


# ==============================
# PASSWORD HASHING
# ==============================

def hash_password(password):

    validate_password(password)

    return generate_password_hash(
        password,
        method=PASSWORD_HASH_METHOD,
        salt_length=16
    )


# ==============================
# PASSWORD VERIFICATION
# ==============================

def verify_password(password, password_hash):

    if not isinstance(password, str):
        return False

    if not isinstance(password_hash, str):
        return False

    if not password or not password_hash:
        return False

    if len(password) > MAX_PASSWORD_LENGTH:
        return False

    try:

        return check_password_hash(
            password_hash,
            password
        )

    except (ValueError, TypeError):

        return False
