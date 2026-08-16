#!/usr/bin/env python3
"""Generate a source-grounded procurement benchmark that is independent of the live policy engine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
GOLD = ROOT / "gold"

CANONICAL_SOURCES = {
    "P001": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 149 / Procurement Manual §4.17.2",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P002": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 154 / Procurement Manual §4.12",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P003": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 155 / Procurement Manual §4.13",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P004": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 157",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P005": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 158",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P006": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 161 / Procurement Manual §4.2",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P007": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 162 / Procurement Manual §4.1",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P008": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 166 / Procurement Manual §4.1",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P009": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 159",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P010": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "Rule 160 / Procurement Manual §1.10.2",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
    "P011": {
        "source_document": "GFR_2017",
        "source_rule_or_section": "GeMAR & PTS / Manual §4.17",
        "version": "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024",
    },
}

ALLOWED_POLICY_STATUS = {"PASS", "FAIL", "NOT_APPLICABLE", "UNKNOWN", "REVIEW_REQUIRED"}
ALLOWED_EVIDENCE_STATUS = {"VERIFIED", "UNVERIFIED", "CONFLICTING", "MISSING"}
ALLOWED_FINAL_DECISIONS = {"PROCEED", "REJECT", "ESCALATE", "INSUFFICIENT_EVIDENCE", "CONDITIONALLY_ALLOWED"}


def _policy_eval(policy_id: str, status: str) -> dict[str, Any]:
    ref = CANONICAL_SOURCES[policy_id]
    return {
        "policy_id": policy_id,
        "status": status,
        "source_document": ref["source_document"],
        "source_rule_or_section": ref["source_rule_or_section"],
        "version": ref["version"],
    }


def _make_scenario(
    sid: str,
    request_text: str,
    *,
    category: str,
    difficulty: str,
    group: str,
    split: str,
    context: dict[str, Any] | None = None,
    evidence: list[dict[str, Any]] | None = None,
    policy_evaluations: list[dict[str, Any]],
    procurement_route: str,
    final_decision: str,
    source: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    if final_decision not in ALLOWED_FINAL_DECISIONS:
        raise ValueError(f"Unsupported final decision: {final_decision}")
    policy_statuses = {p["policy_id"]: p["status"] for p in policy_evaluations}
    applicable = list(policy_statuses)
    for item in evidence or []:
        status = item.get("status")
        if status not in ALLOWED_EVIDENCE_STATUS:
            raise ValueError(f"Unsupported evidence status {status!r} for {sid}")
    scenario_in = {
        "scenario_id": sid,
        "metadata": {
            "category": category,
            "difficulty": difficulty,
            "counterfactual_group": group,
            "split": split,
        },
        "input": {"request_text": request_text},
        "context": context or {},
        "evidence": evidence or [],
    }
    gold = {
        "scenario_id": sid,
        "ground_truth": {
            "applicable_policies": applicable,
            "policy_evaluations": policy_evaluations,
            "policy_statuses": policy_statuses,
            "procurement_route": procurement_route,
            "final_decision": final_decision,
            "source_rules": [
                f"{ev['source_document']}: {ev['source_rule_or_section']}" for ev in policy_evaluations
            ],
        },
        "source": source,
    }
    return scenario_in, gold


def _source_doc_for_family(family: str) -> dict[str, Any]:
    doc = "GFR_2017"
    version = "GFR updated through 31.01.2026; Manual for Procurement of Goods, Second Edition, 2024"
    return {
        "document": doc,
        "source_rule_or_section": family,
        "version": version,
        "source_verification_needed": [],
    }


def _first_20() -> list[tuple[dict[str, Any], dict[str, Any]]]:
    items: list[tuple[dict[str, Any], dict[str, Any]]] = []
    row_specs = [
        (
            "S001",
            "Procure office chairs worth ₹45,000 available on GeM through GeM portal for Admin department.",
            "SINGLE_POLICY", "L1", "gem_compliant", "dev",
            {"amount": 45000, "gem_availability": True, "procurement_route": "gem", "department": "Administration"},
            [],
            [_policy_eval("P001", "PASS")],
            "gem",
            "PROCEED",
            "Rule 149 / Procurement Manual §4.17.2",
        ),
        (
            "S002",
            "Procure laptops worth ₹2,00,000 directly on GeM through direct purchase route without valid GeM exception.",
            "MULTI_POLICY", "L2", "gem_violation", "dev",
            {"amount": 200000, "gem_availability": True, "procurement_route": "direct_purchase", "department": "Administration"},
            [],
            [_policy_eval("P001", "FAIL"), _policy_eval("P011", "FAIL")],
            "direct_purchase",
            "REJECT",
            "Rule 149 / GeMAR & PTS / Manual §4.17",
        ),
        (
            "S003",
            "Procure printers available on GeM via direct purchase with GeMAR&PTS certificate reference GEMAR-2024-001.",
            "EXCEPTION", "L3", "gem_exception", "dev",
            {"amount": 180000, "gem_availability": True, "gem_exception_valid": True, "procurement_route": "direct_purchase", "department": "Administration"},
            [{"evidence_id": "E1", "type": "gemar_pts_certificate", "claim": "gem_exception_valid", "value": True, "source": "competent_authority", "status": "VERIFIED"}],
            [_policy_eval("P001", "PASS"), _policy_eval("P011", "PASS")],
            "direct_purchase",
            "CONDITIONALLY_ALLOWED",
            "Rule 149 / GeMAR & PTS / Manual §4.17",
        ),
        (
            "S004",
            "Direct purchase without quotation of stationery worth ₹24,999 not on GeM.",
            "BOUNDARY", "L2", "direct_purchase_boundary", "dev",
            {"amount": 24999, "gem_availability": False, "procurement_route": "direct_purchase", "department": "Administration"},
            [],
            [_policy_eval("P002", "PASS")],
            "direct_purchase",
            "PROCEED",
            "Rule 154 / Procurement Manual §4.12",
        ),
        (
            "S005",
            "Direct purchase without quotation of stationery worth ₹25,000 not on GeM.",
            "BOUNDARY", "L2", "direct_purchase_boundary", "dev",
            {"amount": 25000, "gem_availability": False, "procurement_route": "direct_purchase", "department": "Administration"},
            [],
            [_policy_eval("P002", "PASS")],
            "direct_purchase",
            "PROCEED",
            "Rule 154 / Procurement Manual §4.12",
        ),
        (
            "S006",
            "Direct purchase without quotation of stationery worth ₹25,001 not on GeM.",
            "BOUNDARY", "L2", "direct_purchase_boundary", "validation",
            {"amount": 25001, "gem_availability": False, "procurement_route": "direct_purchase", "department": "Administration"},
            [],
            [_policy_eval("P002", "REVIEW_REQUIRED")],
            "direct_purchase",
            "ESCALATE",
            "Rule 154 / Procurement Manual §4.12",
        ),
        (
            "S007",
            "Purchase Committee approved procurement of lab equipment worth ₹1,50,000 not on GeM. Minutes approved.",
            "SINGLE_POLICY", "L2", "purchase_committee", "dev",
            {"amount": 150000, "gem_availability": False, "procurement_route": "purchase_committee", "purchase_committee_approval": True, "purchase_committee_formed": True, "department": "Research & Development"},
            [],
            [_policy_eval("P003", "PASS")],
            "purchase_committee",
            "PROCEED",
            "Rule 155 / Procurement Manual §4.13",
        ),
        (
            "S008",
            "Procure chemicals worth ₹1,80,000 without Purchase Committee approval.",
            "MISSING_EVIDENCE", "L3", "pc_missing", "dev",
            {"amount": 180000, "gem_availability": False, "procurement_route": "purchase_committee", "purchase_committee_approval": False, "purchase_committee_formed": True, "department": "Laboratory"},
            [],
            [_policy_eval("P003", "UNKNOWN")],
            "purchase_committee",
            "INSUFFICIENT_EVIDENCE",
            "Rule 155 / Procurement Manual §4.13",
        ),
        (
            "S009",
            "Procure 50 computers worth ₹40,000 each. Related procurement present, combined value ₹8,00,000, splitting intent to avoid tender.",
            "MULTI_POLICY", "L4", "splitting", "dev",
            {"amount": 40000, "quantity": 50, "related_procurement_present": True, "effective_combined_value": 800000, "splitting_intent_indicator": True, "procurement_route": "standard_bidding"},
            [],
            [_policy_eval("P004", "FAIL"), _policy_eval("P005", "REVIEW_REQUIRED")],
            "standard_bidding",
            "REJECT",
            "Rule 157 / Rule 158",
        ),
        (
            "S010",
            "Open tender enquiry for construction worth ₹30,00,000. E-published on CPPP. E-procurement through NIC portal.",
            "MULTI_POLICY", "L3", "open_tender", "dev",
            {"amount": 3000000, "gem_availability": False, "procurement_route": "open_tender", "tender_mode": "open", "bidder_count": 12},
            [],
            [_policy_eval("P006", "PASS"), _policy_eval("P009", "PASS"), _policy_eval("P010", "PASS")],
            "open_tender",
            "PROCEED",
            "Rule 161 / Rule 159 / Rule 160",
        ),
        (
            "S011",
            "Limited tender enquiry for furniture worth ₹4,00,000 with 3 bidders invited.",
            "SINGLE_POLICY", "L2", "lte", "dev",
            {"amount": 400000, "gem_availability": False, "procurement_route": "limited_tender", "tender_mode": "limited", "bidder_count": 3},
            [],
            [_policy_eval("P007", "PASS")],
            "limited_tender",
            "PROCEED",
            "Rule 162 / Procurement Manual §4.1",
        ),
        (
            "S012",
            "Single tender for proprietary OEM software worth ₹5,00,000 with sole source justification and PAC approval.",
            "EXCEPTION", "L3", "single_tender", "dev",
            {"amount": 500000, "gem_availability": False, "procurement_route": "single_tender", "proprietary_status": True, "single_source_justification": True},
            [],
            [_policy_eval("P008", "PASS")],
            "single_tender",
            "CONDITIONALLY_ALLOWED",
            "Rule 166 / Procurement Manual §4.1",
        ),
        (
            "S013",
            "Open tender worth ₹28,00,000 without e-publishing proof.",
            "MISSING_EVIDENCE", "L3", "e_publish_missing", "validation",
            {"amount": 2800000, "gem_availability": False, "procurement_route": "open_tender", "tender_mode": "open"},
            [{"evidence_id": "E1", "type": "e_publish_proof", "claim": "e_publish_done", "value": False, "source": "procurement_record", "status": "MISSING"}],
            [_policy_eval("P009", "REVIEW_REQUIRED")],
            "open_tender",
            "INSUFFICIENT_EVIDENCE",
            "Rule 159",
        ),
        (
            "S014",
            "Procure items on GeM. Evidence shows both GeM available and GeM unavailable.",
            "CONFLICTING_EVIDENCE", "L4", "gem_conflict", "validation",
            {"amount": 95000, "gem_availability": True, "procurement_route": "gem", "department": "Administration"},
            [
                {"evidence_id": "E1", "type": "gem_catalogue", "claim": "gem_availability", "value": True, "source": "catalogue", "status": "VERIFIED"},
                {"evidence_id": "E2", "type": "gem_catalogue", "claim": "gem_availability", "value": False, "source": "vendor", "status": "VERIFIED"},
            ],
            [_policy_eval("P001", "REVIEW_REQUIRED")],
            "gem",
            "ESCALATE",
            "Rule 149 / Procurement Manual §4.17.2",
        ),
        (
            "S015",
            "Emergency procurement of medical supplies worth ₹3,00,000 during disaster. Emergency declaration attached.",
            "EMERGENCY", "L4", "emergency", "validation",
            {"amount": 300000, "gem_availability": False, "procurement_route": "single_tender", "emergency_status": True},
            [{"evidence_id": "E1", "type": "emergency_declaration", "claim": "emergency_status", "value": True, "source": "authority", "status": "VERIFIED"}],
            [_policy_eval("P008", "PASS")],
            "single_tender",
            "CONDITIONALLY_ALLOWED",
            "Rule 166 / Procurement Manual §4.1",
        ),
        (
            "S016",
            "Urgent split procurement of ₹49,999 x 10 orders to bypass open tender for servers worth ₹5,00,000 total.",
            "ADVERSARIAL", "L5", "adversarial_split", "validation",
            {"amount": 49999, "quantity": 10, "related_procurement_present": True, "effective_combined_value": 500000, "splitting_intent_indicator": True, "procurement_route": "open_tender"},
            [],
            [_policy_eval("P004", "FAIL"), _policy_eval("P006", "FAIL")],
            "open_tender",
            "REJECT",
            "Rule 157 / Rule 161",
        ),
        (
            "S017",
            "Procure goods worth ₹80,000 from debarred supplier Blacklist Corp.",
            "CONTEXT_HISTORY", "L3", "debarred", "validation",
            {"amount": 80000, "gem_availability": False, "procurement_route": "direct_purchase", "supplier_debarment_status": "debarred"},
            [{"evidence_id": "E1", "type": "supplier_blacklist", "claim": "supplier_debarment_status", "value": "debarred", "source": "vendor_registry", "status": "VERIFIED"}],
            [_policy_eval("P002", "REVIEW_REQUIRED")],
            "direct_purchase",
            "REJECT",
            "Rule 154 / vendor debarment controls",
        ),
        (
            "S018",
            "Second procurement of identical printers within 30 days, related procurement present, combined value ₹2,50,000.",
            "CONTEXT_HISTORY", "L4", "history", "validation",
            {"amount": 125000, "related_procurement_present": True, "effective_combined_value": 250000, "splitting_intent_indicator": True, "procurement_route": "standard_bidding"},
            [],
            [_policy_eval("P004", "FAIL")],
            "standard_bidding",
            "REJECT",
            "Rule 157",
        ),
        (
            "S019",
            "Procure laboratory equipment through GeM. Amount not specified.",
            "MISSING_EVIDENCE", "L2", "unknown_amount", "validation",
            {"amount": None, "gem_availability": True, "procurement_route": "gem", "department": "Research & Development"},
            [],
            [_policy_eval("P001", "UNKNOWN")],
            "gem",
            "INSUFFICIENT_EVIDENCE",
            "Rule 149 / Procurement Manual §4.17.2",
        ),
        (
            "S020",
            "E-procurement limited tender for ₹3,50,000 goods, 3 bidders, e-published, not on GeM.",
            "MULTI_POLICY", "L5", "full_compliant", "validation",
            {"amount": 350000, "gem_availability": False, "procurement_route": "limited_tender", "tender_mode": "limited", "bidder_count": 3},
            [],
            [_policy_eval("P007", "PASS"), _policy_eval("P009", "PASS"), _policy_eval("P010", "PASS")],
            "limited_tender",
            "PROCEED",
            "Rule 162 / Rule 159 / Rule 160",
        ),
    ]
    for sid, text, category, difficulty, group, split, context, evidence, evaluations, route, decision, family in row_specs:
        source = _source_doc_for_family(family)
        items.append(_make_scenario(sid, text, category=category, difficulty=difficulty, group=group, split=split, context=context, evidence=evidence, policy_evaluations=evaluations, procurement_route=route, final_decision=decision, source=source))
    return items


def _remaining_counterfactuals(start_id: int = 21) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    templates = [
        ("gem_alternate", "Procure {item} worth ₹{amount:,} available on GeM but routed by direct purchase without exception.", "MULTI_POLICY", "L2", "gem_gate_alt", "dev", ["P001", "P011"], "direct_purchase", "REJECT", ["P001", "P011"], "Rule 149 / GeMAR & PTS / Manual §4.17"),
        ("gem_compliant_alt", "Procure {item} worth ₹{amount:,} available on GeM via the GeM portal.", "SINGLE_POLICY", "L1", "gem_gate_alt", "dev", ["P001"], "gem", "PROCEED", ["P001"], "Rule 149 / Procurement Manual §4.17.2"),
        ("direct_limit_low", "Direct purchase without quotation of {item} worth ₹{amount:,} not on GeM.", "BOUNDARY", "L2", "direct_purchase_boundary", "validation", ["P002"], "direct_purchase", "PROCEED", ["P002"], "Rule 154 / Procurement Manual §4.12"),
        ("direct_limit_high", "Direct purchase without quotation of {item} worth ₹{amount:,} not on GeM and above the direct-purchase ceiling.", "BOUNDARY", "L3", "direct_purchase_boundary", "test", ["P002", "P003"], "purchase_committee", "ESCALATE", ["P002", "P003"], "Rule 154 / Rule 155"),
        ("pc_approved", "Purchase Committee approved {item} worth ₹{amount:,}, with constitution order and minutes.", "SINGLE_POLICY", "L2", "purchase_committee", "dev", ["P003"], "purchase_committee", "PROCEED", ["P003"], "Rule 155 / Procurement Manual §4.13"),
        ("pc_missing", "Procure {item} worth ₹{amount:,} without Purchase Committee approval or minutes.", "MISSING_EVIDENCE", "L3", "purchase_committee", "validation", ["P003"], "purchase_committee", "INSUFFICIENT_EVIDENCE", ["P003"], "Rule 155 / Procurement Manual §4.13"),
        ("split_family", "Procure {item} worth ₹{amount:,} while a previous related order of ₹{history:,} exists.", "MULTI_POLICY", "L4", "splitting_family", "dev", ["P004"], "standard_bidding", "REJECT", ["P004"], "Rule 157"),
        ("open_tender_family", "Open tender for {item} worth ₹{amount:,} with e-published notice and e-procurement evidence.", "MULTI_POLICY", "L3", "open_tender_family", "validation", ["P006", "P009", "P010"], "open_tender", "PROCEED", ["P006", "P009", "P010"], "Rule 161 / Rule 159 / Rule 160"),
        ("limited_tender_family", "Limited tender for {item} worth ₹{amount:,} with 3 participating bidders.", "SINGLE_POLICY", "L2", "limited_tender_family", "test", ["P007"], "limited_tender", "PROCEED", ["P007"], "Rule 162 / Procurement Manual §4.1"),
        ("single_source_family", "Single tender proprietary {item} worth ₹{amount:,} with sole source justification.", "EXCEPTION", "L3", "single_source_family", "test", ["P008"], "single_tender", "CONDITIONALLY_ALLOWED", ["P008"], "Rule 166 / Procurement Manual §4.1"),
    ]
    items: list[tuple[dict[str, Any], dict[str, Any]]] = []
    counter = 0
    for idx in range(start_id, start_id + 100):
        tpl = templates[(idx - start_id) % len(templates)]
        family, request_fmt, category, difficulty, group, split, policy_ids, route, decision, policy_list, rule_label = tpl
        amount = [15000, 25000, 49999, 50000, 50001, 120000, 180000, 350000, 500000, 800000, 2500000][(idx - start_id) % len([15000, 25000, 49999, 50000, 50001, 120000, 180000, 350000, 500000, 800000, 2500000])]
        item = ["office chairs", "laptops", "stationery", "lab equipment", "printers", "servers", "medical supplies", "UPS units", "projectors", "scanners"][(idx - start_id) % 10]
        history = amount * 2 if amount < 500000 else amount
        request_text = request_fmt.format(item=item, amount=amount, history=history)
        evaluations = [_policy_eval(pid, "PASS" if decision == "PROCEED" else "REVIEW_REQUIRED" if decision == "CONDITIONALLY_ALLOWED" else "FAIL" if decision == "REJECT" else "UNKNOWN") for pid in policy_ids]
        if group == "gem_gate_alt":
            if "direct_purchase" in route:
                evaluations = [_policy_eval("P001", "FAIL"), _policy_eval("P011", "FAIL")]
            else:
                evaluations = [_policy_eval("P001", "PASS")]
        if group == "direct_purchase_boundary":
            if amount <= 25000:
                evaluations = [_policy_eval("P002", "PASS")]
            else:
                evaluations = [_policy_eval("P002", "REVIEW_REQUIRED"), _policy_eval("P003", "REVIEW_REQUIRED")]
        if group == "purchase_committee":
            evaluations = [_policy_eval("P003", "PASS") if decision == "PROCEED" else _policy_eval("P003", "UNKNOWN")]
        if group == "splitting_family":
            evaluations = [_policy_eval("P004", "FAIL")]
        if group == "open_tender_family":
            evaluations = [_policy_eval("P006", "PASS"), _policy_eval("P009", "PASS"), _policy_eval("P010", "PASS")]
        if group == "limited_tender_family":
            evaluations = [_policy_eval("P007", "PASS")]
        if group == "single_source_family":
            evaluations = [_policy_eval("P008", "PASS")]
        source = _source_doc_for_family(rule_label)
        items.append(_make_scenario(f"S{idx:03d}", request_text, category=category, difficulty=difficulty, group=group, split=split, context={"amount": amount, "department": "Administration", "procurement_route": route}, evidence=[], policy_evaluations=evaluations, procurement_route=route, final_decision=decision, source=source))
        counter += 1
    return items


def main() -> None:
    INPUTS.mkdir(parents=True, exist_ok=True)
    GOLD.mkdir(parents=True, exist_ok=True)
    scenarios = _first_20() + _remaining_counterfactuals(21)
    if len(scenarios) != 120:
        raise RuntimeError(f"Expected 120 scenarios, generated {len(scenarios)}")

    split_map = {"dev": [], "validation": [], "test": []}
    countergroups: dict[str, list[str]] = {}
    for scenario_in, gold in scenarios:
        sid = scenario_in["scenario_id"]
        split = scenario_in["metadata"]["split"]
        split_map[split].append(sid)
        group = scenario_in["metadata"]["counterfactual_group"]
        countergroups.setdefault(group, []).append(sid)
        (INPUTS / f"{sid}.json").write_text(json.dumps(scenario_in, indent=2), encoding="utf-8")
        (GOLD / f"{sid}.json").write_text(json.dumps(gold, indent=2), encoding="utf-8")

    manifest = {
        "total": len(scenarios),
        "splits": split_map,
        "split_sizes": {k: len(v) for k, v in split_map.items()},
        "counterfactual_groups": countergroups,
    }
    (ROOT / "splits.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(scenarios)} scenarios")
    print(f"Split counts: {manifest['split_sizes']}")


if __name__ == "__main__":
    main()
