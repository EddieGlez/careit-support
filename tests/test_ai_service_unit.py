
import json
import pytest

from unittest.mock import Mock
from openai import OpenAIError

from ai_service import (
    analyze_ticket,
    TicketAnalysis
)


pytestmark = pytest.mark.unit


# ==============================
# MOCK OPENAI CLIENT
# ==============================

@pytest.fixture
def mock_openai_client(monkeypatch):

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "disabled-for-testing"
    )

    monkeypatch.setenv(
        "OPENAI_MODEL",
        "test-model"
    )

    client = Mock()

    constructor = Mock(
        return_value=client
    )

    monkeypatch.setattr(
        "ai_service.OpenAI",
        constructor
    )

    def block_external_request(*args, **kwargs):
        pytest.fail(
            "Unexpected external HTTP request."
        )

    monkeypatch.setattr(
        "httpx.Client.send",
        block_external_request
    )

    return constructor, client


@pytest.fixture
def sample_ai_result():

    return TicketAnalysis(
        category="Connectivity",
        suggested_priority="High",
        reasoning=(
            "The issue affects application "
            "connectivity."
        ),
        recommendations=[
            "Verify network connectivity.",
            "Review application logs."
        ]
    )


# ==============================
# SUCCESSFUL AI SERVICE RESPONSE
# ==============================

def test_analyze_ticket_success(
    mock_openai_client,
    sample_ai_result
):

    constructor, client = mock_openai_client

    client.responses.parse.return_value = Mock(
        output_parsed=sample_ai_result
    )

    result = analyze_ticket(
        title="Network connectivity issue",
        description="Unable to access application.",
        application="Test Application",
        department="Test Department"
    )

    assert isinstance(result, dict)

    assert result == sample_ai_result.model_dump()

    assert result["category"] == "Connectivity"

    assert result["suggested_priority"] == "High"

    assert len(result["recommendations"]) == 2

    constructor.assert_called_once()

    client.responses.parse.assert_called_once()


# ==============================
# OPENAI CLIENT CONFIGURATION
# ==============================

def test_openai_client_configuration(
    mock_openai_client,
    sample_ai_result
):

    constructor, client = mock_openai_client

    client.responses.parse.return_value = Mock(
        output_parsed=sample_ai_result
    )

    analyze_ticket(
        title="Test issue",
        description="Fictional test description.",
        application="Test Application",
        department="Test Department"
    )

    kwargs = constructor.call_args.kwargs

    assert kwargs["api_key"] == (
        "disabled-for-testing"
    )

    assert kwargs["timeout"] == 30

    assert kwargs["max_retries"] == 0



# ==============================
# AI REQUEST CONFIGURATION
# ==============================

def test_ai_request_configuration(
    mock_openai_client,
    sample_ai_result
):

    constructor, client = mock_openai_client

    client.responses.parse.return_value = Mock(
        output_parsed=sample_ai_result
    )

    analyze_ticket(
        title="Test issue",
        description="Fictional test description.",
        application="Test Application",
        department="Test Department"
    )

    kwargs = client.responses.parse.call_args.kwargs

    assert kwargs["model"] == "test-model"

    assert kwargs["text_format"] is TicketAnalysis

    assert kwargs["max_output_tokens"] == 1000

    assert kwargs["store"] is False


# ==============================
# AI INPUT PAYLOAD
# ==============================

def test_ai_request_contains_ticket_data(
    mock_openai_client,
    sample_ai_result
):

    constructor, client = mock_openai_client

    client.responses.parse.return_value = Mock(
        output_parsed=sample_ai_result
    )

    analyze_ticket(
        title="QA Network Issue",
        description="QA Connection Failure",
        application="QA Application",
        department="QA Department"
    )

    kwargs = client.responses.parse.call_args.kwargs

    request_input = json.dumps(
        kwargs["input"]
    )

    assert "QA Network Issue" in request_input

    assert "QA Connection Failure" in request_input

    assert "QA Application" in request_input

    assert "QA Department" in request_input

    assert "disabled-for-testing" not in request_input



# ==============================
# OPENAI ERROR HANDLING
# ==============================

def test_ai_service_error(
    mock_openai_client
):

    constructor, client = mock_openai_client

    client.responses.parse.side_effect = (
        OpenAIError("Simulated API failure")
    )

    with pytest.raises(OpenAIError):

        analyze_ticket(
            title="Test issue",
            description="Testing AI failure.",
            application="Test Application",
            department="Test Department"
        )

    client.responses.parse.assert_called_once()
