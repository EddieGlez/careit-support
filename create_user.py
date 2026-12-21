
from getpass import getpass
from os import getenv

import mysql.connector

from auth_service import (
    create_user,
    VALID_ROLES
)

from password_service import (
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH
)


# ==============================
# CREATE USER CLI
# ==============================

def main():

    print("\n" + "=" * 45)
    print("CAREIT SUPPORT")
    print("User Account Management")
    print("=" * 45)

    # Display target database

    database_name = getenv("DB_NAME")

    if not database_name:

        print("Database configuration is missing.")

        return 1

    print(f"\nTarget database: {database_name}")

    # Collect user information

    full_name = input(
        "\nFull name: "
    ).strip()

    email = input(
        "Email address: "
    ).strip()

    # Display available roles

    print("\nAvailable roles:")

    for role in VALID_ROLES:

        print(f" - {role}")

    # Select user role

    role = input(
        "\nRole [viewer]: "
    ).strip().lower() or "viewer"

    if role not in VALID_ROLES:

        print("\nError: Invalid user role.")

        return 1

    # Password requirements

    print(
        f"\nPassword must contain "
        f"{MIN_PASSWORD_LENGTH} to "
        f"{MAX_PASSWORD_LENGTH} characters."
    )

    password = getpass(
        "Password: "
    )

    confirm_password = getpass(
        "Confirm password: "
    )

    # Verify password confirmation

    if password != confirm_password:

        print("\nError: Passwords do not match.")

        return 1

    # Confirm account creation

    print("\nAccount summary")
    print("-" * 45)

    print(f"Full name: {full_name}")
    print(f"Email: {email}")
    print(f"Role: {role}")
    print(f"Database: {database_name}")

    confirmation = input(
        "\nCreate this account? [y/N]: "
    ).strip().lower()

    if confirmation not in ("y", "yes"):

        print("\nAccount creation cancelled.")

        return 0

    # Create user through authentication service

    try:

        user_id = create_user(

            full_name=full_name,
            email=email,
            password=password,
            role=role

        )

        print("\n" + "=" * 45)
        print("USER CREATED SUCCESSFULLY")
        print("=" * 45)

        print(f"User ID: {user_id}")
        print(f"Full name: {full_name}")
        print(f"Email: {email}")
        print(f"Role: {role}")

        return 0

    except ValueError as error:

        print(f"\nValidation error: {error}")

        return 1

    except mysql.connector.Error:

        print(
            "\nDatabase error. "
            "Verify your database configuration."
        )

        return 1

    except Exception:

        print(
            "\nAn unexpected error occurred "
            "while creating the account."
        )

        return 1


# ==============================
# ENTRY POINT
# ==============================

if __name__ == "__main__":

    try:

        raise SystemExit(main())

    except (KeyboardInterrupt, EOFError):

        print("\nAccount creation cancelled.")

        raise SystemExit(1)
