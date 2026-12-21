
import re

import mysql.connector

from database import connect_database

from password_service import (
    hash_password,
    verify_password,
    MAX_PASSWORD_LENGTH
)


# ==============================
# USER VALIDATION RULES
# ==============================

VALID_ROLES = (
    "admin",
    "analyst",
    "viewer"
)

MAX_NAME_LENGTH = 100

MAX_EMAIL_LENGTH = 254

EMAIL_PATTERN = re.compile(
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
)


# Used to reduce timing differences when
# an account does not exist.

DUMMY_PASSWORD_HASH = hash_password(
    "CareIT dummy authentication value"
)


# ==============================
# EMAIL NORMALIZATION
# ==============================

def normalize_email(email):

    if not isinstance(email, str):

        raise ValueError(
            "Email must be text."
        )

    email = email.strip().lower()

    if not email:

        raise ValueError(
            "Email is required."
        )

    if len(email) > MAX_EMAIL_LENGTH:

        raise ValueError(
            "Email is too long."
        )

    if not EMAIL_PATTERN.fullmatch(email):

        raise ValueError(
            "Invalid email address."
        )

    return email


# ==============================
# CREATE USER
# ==============================

def create_user(
    full_name,
    email,
    password,
    role="viewer"
):

    if not isinstance(full_name, str):

        raise ValueError(
            "Full name must be text."
        )

    full_name = full_name.strip()

    if not full_name:

        raise ValueError(
            "Full name is required."
        )

    if len(full_name) > MAX_NAME_LENGTH:

        raise ValueError(
            "Full name is too long."
        )

    email = normalize_email(email)

    if role not in VALID_ROLES:

        raise ValueError(
            "Invalid user role."
        )

    password_hash = hash_password(password)

    connection = connect_database()

    try:

        cursor = connection.cursor()

        try:

            query = """
                INSERT INTO users (
                    full_name,
                    email,
                    password_hash,
                    role
                )
                VALUES (%s, %s, %s, %s)
            """

            values = (
                full_name,
                email,
                password_hash,
                role
            )

            cursor.execute(query, values)

            user_id = cursor.lastrowid

            connection.commit()

            return user_id

        except mysql.connector.Error as error:

            connection.rollback()

            if error.errno == 1062:

                raise ValueError(
                    "An account with this email "
                    "already exists."
                ) from error

            raise

        finally:

            cursor.close()

    finally:

        connection.close()


# ==============================
# GET USER BY ID
# ==============================

def get_user_by_id(user_id):

    if type(user_id) is not int or user_id <= 0:

        return None

    connection = connect_database()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    role,
                    is_active,
                    created_at,
                    last_login_at
                FROM users
                WHERE user_id = %s
            """

            cursor.execute(
                query,
                (user_id,)
            )

            return cursor.fetchone()

        finally:

            cursor.close()

    finally:

        connection.close()


# ==============================
# GET USER BY EMAIL
# ==============================

def get_user_by_email(email):

    try:

        email = normalize_email(email)

    except ValueError:

        return None

    connection = connect_database()

    try:

        cursor = connection.cursor(
            dictionary=True
        )

        try:

            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    role,
                    is_active,
                    created_at,
                    last_login_at
                FROM users
                WHERE email = %s
            """

            cursor.execute(
                query,
                (email,)
            )

            return cursor.fetchone()

        finally:

            cursor.close()

    finally:

        connection.close()


# ==============================
# UPDATE LAST LOGIN
# ==============================

def update_last_login(user_id):

    if type(user_id) is not int or user_id <= 0:

        return False

    connection = connect_database()

    try:

        cursor = connection.cursor()

        try:

            query = """
                UPDATE users
                SET last_login_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                  AND is_active = TRUE
            """

            cursor.execute(
                query,
                (user_id,)
            )

            connection.commit()

        except mysql.connector.Error:

            connection.rollback()

            raise

        finally:

            cursor.close()

    finally:

        connection.close()

    return True


# ==============================
# AUTHENTICATE USER
# ==============================

def authenticate_user(email, password):

    if not isinstance(password, str):

        return None

    if not password:

        return None

    if len(password) > MAX_PASSWORD_LENGTH:

        return None

    user = get_user_by_email(email)

    if user is None:

        verify_password(
            password,
            DUMMY_PASSWORD_HASH
        )

        return None

    password_valid = verify_password(
        password,
        user["password_hash"]
    )

    if not password_valid:

        return None

    if not user["is_active"]:

        return None

    update_last_login(
        user["user_id"]
    )

    authenticated_user = get_user_by_id(
        user["user_id"]
    )

    if (
        authenticated_user is None
        or not authenticated_user["is_active"]
    ):

        return None

    return authenticated_user
