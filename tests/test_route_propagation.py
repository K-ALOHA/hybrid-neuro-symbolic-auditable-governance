from pipeline import GovernancePipeline
from policy.engine.interaction_engine import InteractionEngine


def test_selected_route_present_in_facts_used():
    ie = InteractionEngine()
    # scenario: amount above direct purchase limit -> should select purchase_committee
    facts = {
        "amount": 50000,
        # explicit procurement_route omitted to force selection logic
        "gem_availability": False,
        "purchase_committee_formed": True,
    }
    out = ie.evaluate(facts, evidence=None, domain="procurement")
    # InteractionEngine returns the effective route and the facts used for policy evaluation
    selected = out.get("procurement_route")
    facts_used = out.get("facts_used", {})
    assert selected is not None
    # The facts used by PolicyEngine must include the selected route
    assert facts_used.get("procurement_route") == selected


def test_explicit_context_route_overrides_conflicting_neural_route():
    pipeline = GovernancePipeline()
    result = pipeline.run(
        "IT requests a direct purchase for office stationery worth ₹20,000.",
        context={
            "amount": 20000,
            "department": "IT",
            "gem_availability": False,
            "procurement_route": "purchase_committee",
            "route_conflict": True,
        },
    )

    assert result["governor"]["procurement_route"] == "purchase_committee"
    extracted = result["neural"].get("extraction", {})
    assert extracted.get("procurement_route") == "purchase_committee"
