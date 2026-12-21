
from getpass import getpass

from auth_service import create_user


def main():

    print("\nCAREIT SUPPORT")

    print("Create Administrator Account")

    print("=" * 40)

    full_name = input(
        "Full name: "
    ).strip()

    email = input(
        "Email address: "
    ).strip()

    password = getpass(
        "Password: "
    )

    confirm_password = getpass(
        "Confirm password: "
    )

    if password != confirm_password:

        print("Passwords do not match.")

        return 1

    try:

        user_id = create_user(
            full_name=full_name,
            email=email,
            password=password,
            role="admin"
        )

        print(
            "\nAdministrator created successfully."
        )

        print(f"User ID: {user_id}")

        return 0

    except ValueError as error:

        print(f"\nUnable to create account: {error}")

        return 1

    except Exception:

        print("\nUnable to create administrator.")

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
