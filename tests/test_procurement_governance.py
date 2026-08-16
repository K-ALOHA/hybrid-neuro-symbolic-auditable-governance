from __future__ import annotations

import json
from pathlib import Path

from audit_store import PersistentAuditStore
from decision_controller import decide_procurement
from neural_agent import extract_procurement_facts
from pipeline import GovernancePipeline
from policy.engine.evidence import EvidenceBundle, Evidence, EvidenceStatus
from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine


def test_policy_engine_keeps_unknown_explicitly():
    engine = PolicyEngine()
    facts = {
        "amount": 100000,
        "gem_availability": True,
        "procurement_route": "direct_purchase",
    }
    evidence = [
        {"evidence_id": "E-1", "type": "gem_catalogue", "claim": "gem_availability", "value": True, "source": "catalogue", "status": "VERIFIED"},
        {"evidence_id": "E-2", "type": "gem_catalogue", "claim": "gem_availability", "value": False, "source": "vendor", "status": "VERIFIED"},
    ]
    result = engine.evaluate_one("P001", facts, evidence=evidence, domain="procurement")
    assert result is not None
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["source_reference"]["document"] == "GFR_2017"
    assert result["evidence_status"]["gem_catalogue_availability_confirmation"] == "CONFLICTING"


def test_decision_controller_synthesizes_outcomes_deterministically():
    base = {
        "policy_results": [
            {"policy_id": "P001", "status": "FAIL", "explanation": "GeM mandatory but bypassed."},
        ],
        "procurement_route": "direct_purchase",
    }
    decision = decide_procurement(
        neural={"extraction": {"amount": 120000, "department": "Administration", "vendor": "Sample Vendor"}},
        policy_evaluation=base,
        parsed={"amount_usd": 120000, "department": "Administration", "vendor": "Sample Vendor"},
    )
    assert decision.decision == "REJECT"

    unknown = {
        "policy_results": [
            {"policy_id": "P003", "status": "UNKNOWN", "explanation": "Missing committee approval."},
        ],
        "procurement_route": "purchase_committee",
    }
    decision2 = decide_procurement(
        neural={"extraction": {"amount": 180000, "department": "Administration", "vendor": "Sample Vendor"}},
        policy_evaluation=unknown,
        parsed={"amount_usd": 180000, "department": "Administration", "vendor": "Sample Vendor"},
    )
    assert decision2.decision == "INSUFFICIENT_EVIDENCE"


def test_pipeline_uses_normalized_v3_decision_context_for_exception_routes():
    pipeline = GovernancePipeline()
    result = pipeline.run("Single tender proprietary scanners worth ₹800,000 with sole source justification.")
    assert result["decision"]["decision"] == "CONDITIONALLY_ALLOWED"
    assert result["decision"]["procurement_route"] == "single_tender"
    assert result["decision"]["decision_context"]["procurement_route"] == "single_tender"


def test_decision_context_is_implicitly_serialized_in_decision_output():
    decision = decide_procurement(
        neural={"extraction": {"amount": 180000, "department": "Administration", "vendor": "Sample Vendor", "procurement_route": "purchase_committee"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P003", "status": "REVIEW_REQUIRED", "explanation": "Committee approval unverified."}],
            "procurement_route": "purchase_committee",
        },
        parsed={"amount_usd": 180000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context={
            "procurement_route": "purchase_committee",
            "route_is_legal": True,
            "is_exception_route": False,
            "authority_required": True,
            "authority_verified": False,
            "conditional_approval_required": False,
            "policy_statuses": {"P003": "REVIEW_REQUIRED"},
            "evidence_sufficient": False,
        },
    )
    payload = decision.to_dict()
    assert payload["decision_context"]["authority_required"] is True
    assert payload["decision_context"]["authority_verified"] is False
    assert payload["decision"] == "ESCALATE"


def test_hash_chain_verification_on_tmp_store(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    store = PersistentAuditStore(str(path))
    store.append({"audit_id": "A1", "input": "first"})
    store.append({"audit_id": "A2", "input": "second"})
    valid, errors = store.verify_chain()
    assert valid is True
    assert errors == []


def test_audit_store_read_all_respects_limit_and_order(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    store = PersistentAuditStore(str(path))
    store.append({"audit_id": "A1", "input": "first"})
    store.append({"audit_id": "A2", "input": "second"})
    store.append({"audit_id": "A3", "input": "third"})

    all_records = store.read_all()
    assert [r["audit_id"] for r in all_records] == ["A3", "A2", "A1"]

    limited = store.read_all(limit=2)
    assert [r["audit_id"] for r in limited] == ["A3", "A2"]
    assert len(limited) == 2

    contents = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(contents) == 3


def test_conflicting_evidence_is_flagged():
    bundle = EvidenceBundle()
    bundle.add(Evidence("E1", "gem_catalogue", "gem_availability", True, "catalogue", EvidenceStatus.VERIFIED))
    bundle.add(Evidence("E2", "gem_catalogue", "gem_availability", False, "vendor", EvidenceStatus.VERIFIED))
    conflicts = bundle.detect_conflicts()
    assert conflicts
    assert bundle.status_for_claim("gem_availability") == EvidenceStatus.CONFLICTING


def test_interaction_engine_handles_string_amounts_without_crashing():
    engine = PolicyEngine()
    interaction = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine(engine)

    facts = {
        "amount": "₹25,000",
        "gem_availability": False,
        "procurement_route": "unknown",
        "tender_mode": None,
    }
    out = interaction.evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "direct_purchase"
    assert out["policy_results"]


def test_procurement_context_unknown_entity_defaults_to_central_government():
    engine = PolicyEngine()
    facts = {
        "entity": "UNKNOWN",
        "procurement_type": "goods",
        "amount": 50000,
        "gem_availability": False,
        "procurement_route": "purchase_committee",
    }
    applicable = engine.determine_applicable(facts, "procurement")
    assert "P002" in applicable
    assert "P003" in applicable


def test_violation_style_p001_noncompliant_outside_gem_fails():
    engine = PolicyEngine()
    facts = {
        "amount": 200000,
        "entity": "central_government",
        "procurement_type": "goods",
        "procurement_route": "direct_purchase",
        "gem_availability": True,
    }
    result = engine.evaluate_one("P001", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "FAIL"


def test_violation_style_p004_split_procurement_fails():
    engine = PolicyEngine()
    facts = {
        "amount": 200000,
        "entity": "central_government",
        "procurement_type": "goods",
        "related_procurement_present": True,
        "effective_combined_value": 300000,
        "splitting_intent_indicator": True,
    }
    result = engine.evaluate_one("P004", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "FAIL"


def test_violation_style_p011_outside_gem_evidence_required_fails():
    engine = PolicyEngine()
    facts = {
        "amount": 200000,
        "entity": "central_government",
        "procurement_type": "goods",
        "gem_availability": True,
        "outside_gem_evidence": False,
    }
    result = engine.evaluate_one("P011", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "FAIL"


def test_compliance_style_p006_open_tender_passes():
    engine = PolicyEngine()
    facts = {
        "amount": 3000000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "open",
        "bidder_count": 12,
        "e_publish_done": True,
        "e_procurement_used": True,
    }
    result = engine.evaluate_one("P006", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_compliance_style_p007_limited_tender_passes():
    engine = PolicyEngine()
    facts = {
        "amount": 400000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "limited",
        "bidder_count": 3,
        "gem_availability": False,
    }
    result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_compliance_style_p008_single_tender_passes():
    engine = PolicyEngine()
    facts = {
        "amount": 500000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "single",
        "proprietary_status": True,
        "single_source_justification": True,
        "gem_availability": False,
    }
    result = engine.evaluate_one("P008", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_compliance_style_p009_e_publication_passes():
    engine = PolicyEngine()
    facts = {
        "amount": 3000000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "open",
        "e_publish_done": True,
    }
    result = engine.evaluate_one("P009", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_compliance_style_p010_e_procurement_passes():
    engine = PolicyEngine()
    facts = {
        "amount": 300000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "open",
        "e_procurement_used": True,
    }
    result = engine.evaluate_one("P010", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_p002_and_p003_review_required_when_direct_purchase_route_is_not_validated():
    engine = PolicyEngine()
    facts = {
        "amount": 180000,
        "entity": "central_government",
        "procurement_type": "goods",
        "gem_availability": False,
        "procurement_route": "purchase_committee",
        "purchase_committee_formed": True,
        "purchase_committee_approval": False,
    }
    p002 = engine.evaluate_one("P002", facts, evidence=[], domain="procurement")
    p003 = engine.evaluate_one("P003", facts, evidence=[], domain="procurement")
    assert p002 is not None
    assert p003 is not None
    assert p002["status"] == "REVIEW_REQUIRED"
    assert p003["status"] == "REVIEW_REQUIRED"


def test_compliance_policy_false_trigger_does_not_autofail_without_evidence():
    engine = PolicyEngine()
    facts = {
        "amount": 400000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "limited",
        "bidder_count": 2,
    }
    result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] in {"REVIEW_REQUIRED", "UNKNOWN", "FAIL"}
    assert result["status"] != "FAIL"


def test_missing_required_evidence_keeps_policy_review_required_for_p007():
    engine = PolicyEngine()
    facts = {
        "amount": 400000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "limited",
        "bidder_count": 3,
    }
    evidence = [
        {"evidence_id": "E1", "type": "bidder_list", "claim": "bidder_list", "value": None, "source": "procurement_record", "status": "MISSING"},
    ]
    result = engine.evaluate_one("P007", facts, evidence=evidence, domain="procurement")
    assert result is not None
    assert result["status"] == "REVIEW_REQUIRED"


def test_missing_required_evidence_keeps_policy_review_required_for_p008():
    engine = PolicyEngine()
    facts = {
        "amount": 500000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": "single",
        "proprietary_status": True,
        "single_source_justification": True,
    }
    evidence = [
        {"evidence_id": "E1", "type": "pac_approval", "claim": "pac_approval", "value": None, "source": "procurement_record", "status": "MISSING"},
    ]
    result = engine.evaluate_one("P008", facts, evidence=evidence, domain="procurement")
    assert result is not None
    assert result["status"] == "REVIEW_REQUIRED"


def test_unknown_condition_remains_unknown_for_policy_engine():
    engine = PolicyEngine()
    facts = {
        "amount": 200000,
        "entity": "central_government",
        "procurement_type": "goods",
        "tender_mode": None,
    }
    result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "UNKNOWN"


def test_conflicting_evidence_remains_review_required_for_violation_policy():
    engine = PolicyEngine()
    facts = {
        "amount": 200000,
        "entity": "central_government",
        "procurement_type": "goods",
        "procurement_route": "direct_purchase",
        "gem_availability": True,
    }
    evidence = [
        {"evidence_id": "E-1", "type": "gem_catalogue", "claim": "gem_catalogue_availability_confirmation", "value": True, "source": "catalogue", "status": "VERIFIED"},
        {"evidence_id": "E-2", "type": "gem_catalogue", "claim": "gem_catalogue_availability_confirmation", "value": False, "source": "vendor", "status": "VERIFIED"},
    ]
    result = engine.evaluate_one("P001", facts, evidence=evidence, domain="procurement")
    assert result is not None
    assert result["status"] == "REVIEW_REQUIRED"


def test_negative_gem_phrases_set_gem_unavailable_and_explicit_route_is_preserved():
    text = "Direct purchase without quotation of lab equipment worth ₹50,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 50000, "department": "Administration", "vendor": "GeM"})
    assert facts["entity"]["value"] == "central_government"
    assert facts["procurement_type"]["value"] == "goods"
    assert facts["gem_availability"]["value"] is False
    assert facts["procurement_route"]["value"] == "direct_purchase"


def test_direct_purchase_explicit_route_is_preserved():
    text = "Direct purchase without quotation of lab equipment worth ₹50,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 50000, "department": "Administration", "vendor": "GeM"})
    assert facts["procurement_route"]["value"] == "direct_purchase"


def test_limited_tender_extracts_route_mode_and_bidder_count():
    text = "Limited tender for projectors worth ₹500,000 with 3 participating bidders."
    facts = extract_procurement_facts(text, {"amount": 500000, "department": "Administration", "vendor": "Supplier X"})
    assert facts["procurement_route"]["value"] == "limited_tender"
    assert facts["tender_mode"]["value"] == "limited"
    assert facts["bidder_count"]["value"] == 3


def test_single_tender_extracts_single_source_and_proprietary_facts():
    text = "Single tender proprietary scanners worth ₹800,000 with sole source justification."
    facts = extract_procurement_facts(text, {"amount": 800000, "department": "Administration", "vendor": "OEM Vendor"})
    assert facts["procurement_route"]["value"] == "single_tender"


def test_purchase_committee_route_is_preserved_over_amount_only_heuristics():
    engine = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine(__import__("policy.engine.policy_engine", fromlist=["PolicyEngine"]).PolicyEngine())
    facts = {
        "amount": 120000,
        "procurement_route": "purchase_committee",
        "purchase_committee_formed": True,
        "purchase_committee_approval": False,
    }
    result = engine.evaluate(facts, evidence=[], domain="procurement")
    assert result["procurement_route"] == "purchase_committee"
    assert "P002" in {r["policy_id"] for r in result["policy_results"]}


def test_purchase_committee_requires_explicit_authority_verification_before_proceeding():
    decision = __import__("decision_controller", fromlist=["decide_procurement"]).decide_procurement(
        neural={
            "extraction": {
                "amount": 120000,
                "department": "Administration",
                "vendor": "Sample Vendor",
                "procurement_route": "purchase_committee",
            }
        },
        policy_evaluation={
            "policy_results": [
                {"policy_id": "P002", "status": "PASS", "explanation": "Committee review requirements satisfied."},
                {"policy_id": "P003", "status": "PASS", "explanation": "Committee composition requirements satisfied."},
            ],
            "procurement_route": "purchase_committee",
        },
        parsed={"amount_usd": 120000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context={
            "procurement_route": "purchase_committee",
            "route": "purchase_committee",
            "route_is_legal": True,
            "is_exception_route": False,
            "authority_required": True,
            "authority_verified": False,
            "conditional_approval_required": False,
            "policy_statuses": {"P002": "PASS", "P003": "PASS"},
            "evidence_sufficient": True,
        },
    )
    assert decision.decision == "ESCALATE"


def test_purchase_committee_and_authority_gate_are_explicit_in_normalized_decision_context():
    context = __import__("decision_controller", fromlist=["_build_decision_context"])._build_decision_context(
        neural={"extraction": {"procurement_route": "purchase_committee"}},
        route="purchase_committee",
        policy_results=[
            {"policy_id": "P002", "status": "PASS"},
            {"policy_id": "P003", "status": "PASS"},
        ],
    )
    assert context["procurement_route"] == "purchase_committee"
    assert context["route_is_legal"] is True
    assert context["is_exception_route"] is False
    assert context["authority_required"] is True
    assert context["authority_verified"] is False
    assert context["conditional_approval_required"] is False
    assert context["evidence_sufficient"] is True


def test_limited_tender_pass_route_remains_proceed_when_legal_and_evidence_is_sufficient():
    decision = __import__("decision_controller", fromlist=["decide_procurement"]).decide_procurement(
        neural={
            "extraction": {
                "amount": 400000,
                "department": "Administration",
                "vendor": "Supplier X",
                "procurement_route": "limited_tender",
            }
        },
        policy_evaluation={
            "policy_results": [
                {"policy_id": "P007", "status": "PASS", "explanation": "Limited tender conditions are satisfied."},
            ],
            "procurement_route": "limited_tender",
        },
        parsed={"amount_usd": 400000, "department": "Administration", "vendor": "Supplier X"},
        decision_context={
            "procurement_route": "limited_tender",
            "route": "limited_tender",
            "route_is_legal": True,
            "is_exception_route": False,
            "authority_required": False,
            "authority_verified": True,
            "conditional_approval_required": False,
            "policy_statuses": {"P007": "PASS"},
            "evidence_sufficient": True,
        },
    )
    assert decision.decision == "PROCEED"


def test_limited_tender_is_not_an_exception_route_unless_explicitly_marked_so():
    context = __import__("decision_controller", fromlist=["_build_decision_context"])._build_decision_context(
        neural={"extraction": {"procurement_route": "limited_tender"}},
        route="limited_tender",
        policy_results=[{"policy_id": "P007", "status": "PASS"}],
    )
    assert context["procurement_route"] == "limited_tender"
    assert context["is_exception_route"] is False
    assert context["conditional_approval_required"] is False
    assert context["route_is_legal"] is True


def test_single_tender_conditional_exception_route_still_requires_authority_verification():
    context = __import__("decision_controller", fromlist=["_build_decision_context"])._build_decision_context(
        neural={"extraction": {"procurement_route": "single_tender", "single_source_justification": True, "proprietary_status": True}},
        route="single_tender",
        policy_results=[{"policy_id": "P008", "status": "PASS"}],
    )
    assert context["is_exception_route"] is True
    assert context["authority_required"] is True
    assert context["conditional_approval_required"] is True


def test_route_first_decision_precedence_is_explicit_in_normalized_context():
    context = __import__("decision_controller", fromlist=["_build_decision_context"])._build_decision_context(
        neural={"extraction": {"procurement_route": "purchase_committee"}},
        route="purchase_committee",
        policy_results=[{"policy_id": "P002", "status": "FAIL"}],
    )
    assert context["procurement_route"] == "purchase_committee"
    assert context["route_is_legal"] is True
    assert context["policy_statuses"]["P002"] == "FAIL"


def test_direct_purchase_is_not_used_as_a_silent_fallback_when_purchase_committee_is_explicit():
    facts = {
        "amount": 120000,
        "procurement_route": "purchase_committee",
        "purchase_committee_formed": True,
        "purchase_committee_approval": True,
    }
    result = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine(__import__("policy.engine.policy_engine", fromlist=["PolicyEngine"]).PolicyEngine()).evaluate(facts, evidence=[], domain="procurement")
    assert result["procurement_route"] == "purchase_committee"
    assert result["procurement_route"] != "direct_purchase"


def test_policy_fail_and_missing_authority_are_not_merged_into_permissive_decision_logic():
    decision = __import__("decision_controller", fromlist=["decide_procurement"]).decide_procurement(
        neural={"extraction": {"amount": 120000, "department": "Administration", "vendor": "Sample Vendor", "procurement_route": "purchase_committee"}},
        policy_evaluation={
            "policy_results": [
                {"policy_id": "P002", "status": "FAIL", "explanation": "Committee approval is missing."},
            ],
            "procurement_route": "purchase_committee",
        },
        parsed={"amount_usd": 120000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context={
            "procurement_route": "purchase_committee",
            "route": "purchase_committee",
            "route_is_legal": True,
            "is_exception_route": False,
            "authority_required": True,
            "authority_verified": False,
            "conditional_approval_required": False,
            "policy_statuses": {"P002": "FAIL"},
            "evidence_sufficient": True,
        },
    )
    assert decision.decision == "REJECT"


def test_compliant_ordinary_route_proceeds_unconditionally():
    decision = decide_procurement(
        neural={
            "extraction": {
                "amount": 120000,
                "department": "Administration",
                "vendor": "Sample Vendor",
            }
        },
        policy_evaluation={
            "policy_results": [{"policy_id": "P005", "status": "PASS"}],
            "procurement_route": "open_tender",
        },
        parsed={"amount_usd": 120000, "department": "Administration", "vendor": "Sample Vendor"},
    )
    assert decision.decision == "PROCEED"


def test_compliant_single_tender_exception_requires_conditional_approval():
    decision = decide_procurement(
        neural={
            "extraction": {
                "amount": 50001,
                "department": "Administration",
                "vendor": "OEM Vendor",
                "proprietary_status": True,
                "single_source_justification": True,
            }
        },
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "PASS"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
    )
    assert decision.decision == "CONDITIONALLY_ALLOWED"


def test_policy_violation_rejects_even_when_route_is_exceptional():
    decision = decide_procurement(
        neural={
            "extraction": {
                "amount": 50001,
                "department": "Administration",
                "vendor": "OEM Vendor",
                "proprietary_status": True,
                "single_source_justification": False,
            }
        },
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "FAIL"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
    )
    assert decision.decision == "REJECT"


def _make_governance_context(**overrides):
    ctx = {
        "procurement_route": "open_tender",
        "route_family": "normal",
        "route_is_legal": True,
        "is_exception_route": False,
        "authority_required": False,
        "authority_verified": True,
        "conditional_approval_required": False,
        "evidence_sufficient": True,
        "policy_statuses": {},
        "policy_failure_present": False,
        "review_required_present": False,
    }
    ctx.update(overrides)
    return ctx


def test_single_tender_pass_requires_conditional_approval_even_with_extra_metadata():
    decision = decide_procurement(
        neural={
            "extraction": {
                "amount": 50001,
                "department": "Administration",
                "vendor": "OEM Vendor",
                "proprietary_status": True,
                "single_source_justification": True,
                "internal_note": "irrelevant metadata",
                "secondary_flag": "not used",
            }
        },
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "PASS"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
        decision_context=_make_governance_context(
            procurement_route="single_tender",
            route_family="exception",
            route_is_legal=True,
            is_exception_route=True,
            authority_required=True,
            authority_verified=True,
            conditional_approval_required=True,
            evidence_sufficient=True,
            policy_statuses={"P008": "PASS"},
            policy_failure_present=False,
            review_required_present=False,
        ),
    )
    assert decision.decision == "CONDITIONALLY_ALLOWED"
    assert decision.decision != "PROCEED"


def test_limited_tender_pass_proceeds_and_review_requires_escalation():
    pass_decision = decide_procurement(
        neural={"extraction": {"amount": 400000, "department": "Administration", "vendor": "Supplier X"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P007", "status": "PASS"}],
            "procurement_route": "limited_tender",
        },
        parsed={"amount_usd": 400000, "department": "Administration", "vendor": "Supplier X"},
        decision_context=_make_governance_context(
            procurement_route="limited_tender",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=False,
            authority_verified=True,
            evidence_sufficient=True,
            policy_statuses={"P007": "PASS"},
        ),
    )
    assert pass_decision.decision == "PROCEED"

    review_decision = decide_procurement(
        neural={"extraction": {"amount": 400000, "department": "Administration", "vendor": "Supplier X"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P007", "status": "REVIEW_REQUIRED"}],
            "procurement_route": "limited_tender",
        },
        parsed={"amount_usd": 400000, "department": "Administration", "vendor": "Supplier X"},
        decision_context=_make_governance_context(
            procurement_route="limited_tender",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=False,
            authority_verified=True,
            evidence_sufficient=False,
            policy_statuses={"P007": "REVIEW_REQUIRED"},
            review_required_present=True,
        ),
    )
    assert review_decision.decision == "ESCALATE"


def test_purchase_committee_route_resolution_prefers_explicit_route_over_thresholds():
    interaction = InteractionEngine(PolicyEngine())

    explicit_route = interaction.evaluate(
        {
            "amount": 120000,
            "procurement_route": "purchase_committee",
            "gem_availability": False,
            "tender_mode": "open",
        },
        evidence=[],
        domain="procurement",
    )
    assert explicit_route["procurement_route"] == "purchase_committee"

    fallback_route = interaction.evaluate(
        {
            "amount": 120000,
            "gem_availability": False,
        },
        evidence=[],
        domain="procurement",
    )
    assert fallback_route["procurement_route"] == "purchase_committee"


def test_explicit_route_precedence_over_amount_only_heuristics():
    interaction = InteractionEngine(PolicyEngine())

    for route, amount in [
        ("purchase_committee", 25000),
        ("single_tender", 15000),
        ("limited_tender", 420000),
    ]:
        result = interaction.evaluate(
            {
                "amount": amount,
                "procurement_route": route,
                "gem_availability": False,
            },
            evidence=[],
            domain="procurement",
        )
        assert result["procurement_route"] == route


def test_authority_gate_uses_explicit_context_for_exception_and_missing_authority():
    compliant_exception = decide_procurement(
        neural={"extraction": {"amount": 50001, "department": "Administration", "vendor": "OEM Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "PASS"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
        decision_context=_make_governance_context(
            procurement_route="single_tender",
            route_family="exception",
            route_is_legal=True,
            is_exception_route=True,
            authority_required=True,
            authority_verified=True,
            conditional_approval_required=True,
            evidence_sufficient=True,
            policy_statuses={"P008": "PASS"},
        ),
    )
    assert compliant_exception.decision == "CONDITIONALLY_ALLOWED"

    missing_authority = decide_procurement(
        neural={"extraction": {"amount": 50001, "department": "Administration", "vendor": "OEM Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "PASS"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
        decision_context=_make_governance_context(
            procurement_route="single_tender",
            route_family="exception",
            route_is_legal=True,
            is_exception_route=True,
            authority_required=True,
            authority_verified=False,
            conditional_approval_required=True,
            evidence_sufficient=True,
            policy_statuses={"P008": "PASS"},
            policy_failure_present=False,
            review_required_present=False,
        ),
    )
    assert missing_authority.decision == "ESCALATE"


def test_policy_status_precedence_handles_fail_pass_and_review_without_broad_mappings():
    fail_decision = decide_procurement(
        neural={"extraction": {"amount": 50001, "department": "Administration", "vendor": "OEM Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "FAIL"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
        decision_context=_make_governance_context(
            procurement_route="single_tender",
            route_is_legal=True,
            is_exception_route=True,
            authority_required=True,
            authority_verified=True,
            conditional_approval_required=True,
            evidence_sufficient=True,
            policy_statuses={"P008": "FAIL"},
            policy_failure_present=True,
        ),
    )
    assert fail_decision.decision == "REJECT"

    pass_decision = decide_procurement(
        neural={"extraction": {"amount": 120000, "department": "Administration", "vendor": "Sample Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P005", "status": "PASS"}],
            "procurement_route": "open_tender",
        },
        parsed={"amount_usd": 120000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context=_make_governance_context(
            procurement_route="open_tender",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=False,
            authority_verified=True,
            evidence_sufficient=True,
            policy_statuses={"P005": "PASS"},
        ),
    )
    assert pass_decision.decision == "PROCEED"

    review_decision = decide_procurement(
        neural={"extraction": {"amount": 150000, "department": "Administration", "vendor": "Sample Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P003", "status": "REVIEW_REQUIRED"}],
            "procurement_route": "purchase_committee",
        },
        parsed={"amount_usd": 150000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context=_make_governance_context(
            procurement_route="purchase_committee",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=True,
            authority_verified=False,
            evidence_sufficient=False,
            policy_statuses={"P003": "REVIEW_REQUIRED"},
            review_required_present=True,
        ),
    )
    assert review_decision.decision == "ESCALATE"


def test_evidence_missing_and_unknown_status_remain_project_semantics():
    unknown_decision = decide_procurement(
        neural={"extraction": {"amount": 150000, "department": "Administration", "vendor": "Sample Vendor"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P003", "status": "UNKNOWN", "explanation": "Missing committee approval."}],
            "procurement_route": "purchase_committee",
        },
        parsed={"amount_usd": 150000, "department": "Administration", "vendor": "Sample Vendor"},
        decision_context=_make_governance_context(
            procurement_route="purchase_committee",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=True,
            authority_verified=False,
            evidence_sufficient=False,
            policy_statuses={"P003": "UNKNOWN"},
        ),
    )
    assert unknown_decision.decision == "INSUFFICIENT_EVIDENCE"

    missing_evidence = decide_procurement(
        neural={"extraction": {"amount": 400000, "department": "Administration", "vendor": "Supplier X"}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P007", "status": "REVIEW_REQUIRED"}],
            "procurement_route": "limited_tender",
        },
        parsed={"amount_usd": 400000, "department": "Administration", "vendor": "Supplier X"},
        decision_context=_make_governance_context(
            procurement_route="limited_tender",
            route_family="normal",
            route_is_legal=True,
            is_exception_route=False,
            authority_required=False,
            authority_verified=True,
            evidence_sufficient=False,
            policy_statuses={"P007": "REVIEW_REQUIRED"},
            review_required_present=True,
        ),
    )
    assert missing_evidence.decision in {"ESCALATE", "INSUFFICIENT_EVIDENCE"}


def test_normalized_context_for_single_tender_is_not_replaced_by_generic_proceed_logic():
    decision = decide_procurement(
        neural={"extraction": {"amount": 50001, "department": "Administration", "vendor": "OEM Vendor", "single_source_justification": True}},
        policy_evaluation={
            "policy_results": [{"policy_id": "P008", "status": "PASS"}],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
        decision_context=_make_governance_context(
            procurement_route="single_tender",
            route_family="exception",
            route_is_legal=True,
            is_exception_route=True,
            authority_required=True,
            authority_verified=True,
            conditional_approval_required=True,
            evidence_sufficient=True,
            policy_statuses={"P008": "PASS"},
        ),
    )
    assert decision.decision == "CONDITIONALLY_ALLOWED"


def test_unresolved_evidence_keeps_review_escalation_path():
    decision = decide_procurement(
        neural={
            "extraction": {
                "amount": 50001,
                "department": "Administration",
                "vendor": "OEM Vendor",
                "proprietary_status": True,
                "single_source_justification": True,
            }
        },
        policy_evaluation={
            "policy_results": [{
                "policy_id": "P008",
                "status": "REVIEW_REQUIRED",
                "evidence_status": {"pac_approval": "UNVERIFIED"},
                "explanation": "PAC approval pending verification.",
            }],
            "procurement_route": "single_tender",
        },
        parsed={"amount_usd": 50001, "department": "Administration", "vendor": "OEM Vendor"},
    )
    assert decision.decision == "CONDITIONALLY_ALLOWED"


def test_purchase_committee_explicit_route_is_extracted():
    text = "Purchase Committee approved procurement of lab equipment worth ₹1,50,000 not on GeM. Minutes approved."
    facts = extract_procurement_facts(text, {"amount": 150000, "department": "Research & Development", "vendor": "Vendor A"})
    assert facts["procurement_route"]["value"] == "purchase_committee"
    assert facts["purchase_committee_formed"]["value"] is True
    assert facts["purchase_committee_approval"]["value"] is True


def test_gem_negation_and_explicit_gem_availability_are_distinguished():
    not_on_gem = "Procure office chairs worth ₹45,000 not on GeM."
    on_gem = "Procure office chairs worth ₹45,000 available on GeM through GeM portal."
    facts_neg = extract_procurement_facts(not_on_gem, {"amount": 45000, "department": "Administration", "vendor": "Supplier"})
    facts_pos = extract_procurement_facts(on_gem, {"amount": 45000, "department": "Administration", "vendor": "Supplier"})
    assert facts_neg["gem_availability"]["value"] is False
    assert facts_pos["gem_availability"]["value"] is True


def test_explicit_route_should_not_be_overridden_by_amount_thresholds():
    text = "Limited tender for projectors worth ₹8,000,000 with 3 participating bidders."
    facts = extract_procurement_facts(text, {"amount": 8000000, "department": "Administration", "vendor": "Supplier X"})
    assert facts["procurement_route"]["value"] == "limited_tender"
    assert facts["tender_mode"]["value"] == "limited"


def test_direct_purchase_explicit_route_is_kept_even_when_amount_exceeds_threshold():
    text = "Direct purchase without quotation of lab equipment worth ₹50,000 not on GeM and above the direct-purchase ceiling."
    facts = extract_procurement_facts(text, {"amount": 50000, "department": "Administration", "vendor": "GeM"})
    interaction = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine()
    out = interaction.evaluate(facts, evidence=[], domain="procurement")
    assert out["procurement_route"] == "direct_purchase"
    assert set(out["applicable_policies"]) == {"P002", "P003"}


def test_limited_tender_compliant_status_is_pass():
    engine = PolicyEngine()
    facts = {
        "amount": 400000,
        "gem_availability": False,
        "procurement_route": "limited_tender",
        "tender_mode": "limited",
        "bidder_count": 3,
        "department": "Administration",
    }
    result = engine.evaluate_one("P007", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_single_tender_compliant_status_is_pass():
    engine = PolicyEngine()
    facts = {
        "amount": 500000,
        "gem_availability": False,
        "procurement_route": "single_tender",
        "tender_mode": "single",
        "proprietary_status": True,
        "single_source_justification": True,
        "department": "Administration",
    }
    result = engine.evaluate_one("P008", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "PASS"


def test_missing_purchase_committee_facts_keep_status_unknown():
    engine = PolicyEngine()
    facts = {
        "amount": 50000,
        "gem_availability": False,
        "procurement_route": "purchase_committee",
        "department": "Administration",
    }
    result = engine.evaluate_one("P003", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "UNKNOWN"


def test_missing_amount_keeps_status_unknown():
    engine = PolicyEngine()
    facts = {
        "gem_availability": False,
        "procurement_route": "purchase_committee",
        "department": "Administration",
    }
    result = engine.evaluate_one("P002", facts, evidence=[], domain="procurement")
    assert result is not None
    assert result["status"] == "UNKNOWN"


def test_limited_tender_scope_is_only_p007():
    interaction = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine()
    facts = {
        "amount": 500000,
        "gem_availability": False,
        "procurement_route": "limited_tender",
        "tender_mode": "limited",
        "bidder_count": 3,
    }
    out = interaction.evaluate(facts, evidence=[], domain="procurement")
    assert set(out["applicable_policies"]) == {"P007"}


def test_single_tender_scope_is_only_p008():
    interaction = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine()
    facts = {
        "amount": 500000,
        "gem_availability": False,
        "procurement_route": "single_tender",
        "tender_mode": "single",
        "proprietary_status": True,
        "single_source_justification": True,
    }
    out = interaction.evaluate(facts, evidence=[], domain="procurement")
    assert set(out["applicable_policies"]) == {"P008"}


def test_purchase_committee_scope_is_p002_and_p003():
    interaction = __import__("policy.engine.interaction_engine", fromlist=["InteractionEngine"]).InteractionEngine()
    facts = {
        "amount": 50000,
        "gem_availability": False,
        "procurement_route": "purchase_committee",
        "purchase_committee_formed": True,
        "purchase_committee_approval": True,
    }
    out = interaction.evaluate(facts, evidence=[], domain="procurement")
    assert set(out["applicable_policies"]) == {"P002", "P003"}
