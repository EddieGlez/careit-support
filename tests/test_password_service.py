
import pytest

from password_service import (
    validate_password,
    hash_password,
    verify_password,
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH
)


pytestmark = pytest.mark.unit


TEST_PASSWORD = "CareIT Fictional QA Password!"


# ==============================
# PASSWORD VALIDATION
# ==============================

@pytest.mark.parametrize(
    "password",
    [
        None,
        12345,
        True,
        [],
        {},
        "",
        " " * 20,
        "short",
        "A" * (MIN_PASSWORD_LENGTH - 1),
        "A" * (MAX_PASSWORD_LENGTH + 1)
    ]
)
def test_invalid_password(password):

    with pytest.raises(ValueError):

        validate_password(password)


@pytest.mark.parametrize(
    "password",
    [
        "A" * MIN_PASSWORD_LENGTH,
        "A" * MAX_PASSWORD_LENGTH,
        "a long memorable passphrase",
        "Contraseña segura para pruebas"
    ]
)
def test_valid_password(password):

    validate_password(password)


# ==============================
# PASSWORD HASHING
# ==============================

@pytest.fixture(scope="module")
def stored_hash():

    return hash_password(TEST_PASSWORD)


def test_password_is_hashed(stored_hash):

    assert stored_hash != TEST_PASSWORD

    assert TEST_PASSWORD not in stored_hash

    assert stored_hash.startswith("scrypt:")


def test_hash_fits_database_column(stored_hash):

    assert len(stored_hash) <= 255


def test_random_password_salts(stored_hash):

    second_hash = hash_password(TEST_PASSWORD)

    assert stored_hash != second_hash

    assert verify_password(
        TEST_PASSWORD,
        second_hash
    )


# ==============================
# PASSWORD VERIFICATION
# ==============================

def test_correct_password(stored_hash):

    assert verify_password(
        TEST_PASSWORD,
        stored_hash
    ) is True


def test_incorrect_password(stored_hash):

    assert verify_password(
        "IncorrectPassword123!",
        stored_hash
    ) is False


def test_password_case_sensitivity(stored_hash):

    assert verify_password(
        TEST_PASSWORD.lower(),
        stored_hash
    ) is False


def test_password_whitespace_preserved(stored_hash):

    assert verify_password(
        TEST_PASSWORD + " ",
        stored_hash
    ) is False


@pytest.mark.parametrize(
    "password",
    [
        None,
        12345,
        True,
        [],
        {},
        "",
        "A" * (MAX_PASSWORD_LENGTH + 1)
    ]
)
def test_invalid_password_verification(
    password,
    stored_hash
):

    assert verify_password(
        password,
        stored_hash
    ) is False


@pytest.mark.parametrize(
    "invalid_hash",
    [
        None,
        12345,
        [],
        {},
        "",
        "invalid-hash",
        "unsupported$salt$hash"
    ]
)
def test_invalid_stored_hash(invalid_hash):

    assert verify_password(
        TEST_PASSWORD,
        invalid_hash
    ) is False


def test_hash_rejects_invalid_password():

    with pytest.raises(ValueError):

        hash_password("short")
