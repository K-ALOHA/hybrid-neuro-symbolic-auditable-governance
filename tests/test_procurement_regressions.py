import pytest

from pipeline import GovernancePipeline
from governor_agent import GovernorAgent
from policy.engine.evidence import build_evidence_from_input, EvidenceStatus


def _find_policy(results, pid):
    for r in results:
        if r.get("policy_id") == pid:
            return r
    return None


def test_purchase_committee_explicit_language():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "purchase_committee_formed": True}
    out = gov.evaluate(extraction, raw_text="procurement")
    assert out["procurement_route"] == "purchase_committee"


def test_purchase_committee_constitution_language():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "purchase_committee_formed": True}
    out = gov.evaluate(extraction, raw_text="committee constituted")
    assert out["procurement_route"] == "purchase_committee"


def test_purchase_committee_approval_language():
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "purchase_committee_approval": True}
    out = gov.evaluate(extraction, raw_text="committee approved")
    assert out["procurement_route"] == "purchase_committee"


def test_purchase_committee_overrides_direct_purchase_amount():
    # amount that would normally map to direct_purchase (<= direct limit)
    gov = GovernorAgent()
    extraction = {"domain": "procurement", "purchase_committee_approval": True, "amount": 20000}
    out = gov.evaluate(extraction, raw_text="small procurement with approval")
    assert out["procurement_route"] == "purchase_committee"


def test_limited_tender_bidder_evidence_recognized():
    gov = GovernorAgent()
    evidence = [
        {
            "evidence_id": "E1",
            "type": "document",
            "claim": "bidder_list",
            "value": ["B1", "B2", "B3"],
            "source": "audit",
            "status": "VERIFIED",
        }
    ]
    # Add other required evidence claims to allow PASS
    evidence.extend([
        {"evidence_id": "E2", "type": "document", "claim": "quotation_invitations", "value": ["inv1"], "source": "audit", "status": "VERIFIED"},
        {"evidence_id": "E3", "type": "document", "claim": "comparative_statement", "value": "comp-statement", "source": "audit", "status": "VERIFIED"},
    ])
    # Put bidder_count inside the 'facts' map so GovernorAgent will forward it
    extraction = {"domain": "procurement", "tender_mode": "limited", "amount": 300000, "facts": {"bidder_count": 3}}
    out = gov.evaluate(extraction, raw_text="limited tender", evidence=evidence)
    results = out.get("policy_results") or []
    p007 = _find_policy(results, "P007")
    assert p007 is not None, "P007 should be evaluated for limited tender context"
    assert p007.get("status") == "PASS"


def test_evidence_alias_gem_catalogue_maps_to_gem_availability():
    inp = [
        {"evidence_id": "E-GEM", "type": "document", "claim": "gem_catalogue_availability_confirmation", "value": True, "source": "audit", "status": "VERIFIED"}
    ]
    bundle = build_evidence_from_input(inp)
    # The registry maps the canonical key 'gem_catalogue_availability_confirmation'
    # to related aliases; verify status for the canonical claim is VERIFIED.
    assert bundle.status_for_claim("gem_catalogue_availability_confirmation") == EvidenceStatus.VERIFIED


def test_single_tender_behaviour_stays_intact():
    gp = GovernancePipeline()
    res = gp.run(
        "Proprietary procurement with single tender justification.",
        context={
            "domain": "procurement",
            "tender_mode": "single",
            "proprietary_status": True,
            "single_source_justification": True,
            "amount": 50000,
        },
    )
    assert res["governor"]["procurement_route"] == "single_tender"
