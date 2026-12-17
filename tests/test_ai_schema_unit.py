
import pytest

from pydantic import ValidationError

from ai_service import TicketAnalysis

from ai_insights_service import (
    OperationalRisk,
    RecommendedAction,
    OperationalInsights
)


pytestmark = pytest.mark.unit


def test_valid_ticket_analysis():

    analysis = TicketAnalysis(

        category="Authentication",

        suggested_priority="High",

        reasoning="Users cannot access the application.",

        recommendations=[
            "Verify account status.",
            "Review authentication logs."
        ]

    )

    assert analysis.category == "Authentication"

    assert analysis.suggested_priority == "High"


def test_invalid_ticket_priority():

    with pytest.raises(ValidationError):

        TicketAnalysis(

            category="Authentication",

            suggested_priority="Urgent",

            reasoning="Example reasoning.",

            recommendations=["Review issue."]

        )


def test_invalid_ticket_category():

    with pytest.raises(ValidationError):

        TicketAnalysis(

            category="Invalid Category",

            suggested_priority="High",

            reasoning="Example reasoning.",

            recommendations=["Review issue."]

        )


def test_valid_operational_risk():

    risk = OperationalRisk(

        title="Overdue incidents",

        severity="High",

        evidence="Three incidents exceeded SLA targets.",

        potential_impact="Extended service interruptions."

    )

    assert risk.severity == "High"


def test_invalid_risk_severity():

    with pytest.raises(ValidationError):

        OperationalRisk(

            title="Example risk",

            severity="Extreme",

            evidence="Example evidence.",

            potential_impact="Example impact."

        )


def test_valid_recommended_action():

    action = RecommendedAction(

        title="Review incident backlog",

        priority="High",

        rationale="Improve incident prioritization.",

        action_steps=[
            "Review overdue incidents.",
            "Confirm incident ownership."
        ]

    )

    assert len(action.action_steps) == 2


def test_invalid_action_priority():

    with pytest.raises(ValidationError):

        RecommendedAction(

            title="Example action",

            priority="Urgent",

            rationale="Example rationale.",

            action_steps=["Review issue."]

        )


def test_invalid_overall_assessment():

    with pytest.raises(ValidationError):

        OperationalInsights(

            executive_summary="Example summary.",

            overall_assessment="Perfect",

            key_findings=[],

            risks=[],

            recommendations=[],

            limitations=[]

        )


def test_missing_required_ai_fields():

    with pytest.raises(ValidationError):

        OperationalInsights(

            executive_summary="Incomplete response."

        )
