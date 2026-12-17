
import pandas as pd
import pytest

from report_service import sanitize_csv_data


pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    "unsafe_value",
    [
        "=1+1",
        "+123",
        "-123",
        "@example",
        "  =1+1",
        "\tExample",
        "\rExample",
        "\nExample"
    ]
)
def test_csv_formula_sanitization(unsafe_value):

    df = pd.DataFrame({
        "title": [unsafe_value]
    })

    result = sanitize_csv_data(df)

    assert result.iloc[0]["title"] == (
        "'" + unsafe_value
    )


def test_csv_preserves_normal_text():

    df = pd.DataFrame({
        "title": ["Printer unavailable"]
    })

    result = sanitize_csv_data(df)

    assert result.iloc[0]["title"] == (
        "Printer unavailable"
    )


def test_csv_preserves_numeric_values():

    df = pd.DataFrame({
        "monthly_change": [-25.5]
    })

    result = sanitize_csv_data(df)

    assert result.iloc[0]["monthly_change"] == -25.5


def test_csv_sanitizes_column_names():

    df = pd.DataFrame({
        "=example": ["Normal text"]
    })

    result = sanitize_csv_data(df)

    assert result.columns[0] == "'=example"


def test_csv_does_not_modify_original():

    df = pd.DataFrame({
        "title": ["=1+1"]
    })

    sanitize_csv_data(df)

    assert df.iloc[0]["title"] == "=1+1"
