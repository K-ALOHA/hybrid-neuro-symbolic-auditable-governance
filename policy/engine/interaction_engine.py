"""Policy interaction engine — dependency graph and multi-policy evaluation."""

from __future__ import annotations

from typing import Any

from policy.engine.policy_engine import PolicyEngine

# Documented interaction graph
INTERACTION_GRAPH: dict[str, list[str]] = {
    "P001": ["P002", "P003", "P004", "P005", "P006", "P007", "P008", "P011"],
    "P002": ["P003", "P005"],
    "P003": ["P005"],
    "P004": ["P002", "P003", "P005", "P006", "P007", "P008"],
    "P005": ["P006", "P007", "P008", "P009", "P010"],
    "P006": ["P009", "P010"],
    "P007": ["P009", "P010"],
    "P008": ["P009", "P010"],
    "P011": ["P002", "P003", "P005"],
}


def _flatten(val: Any) -> Any:
    if isinstance(val, dict) and "value" in val:
        return val["value"]
    return val


def _coerce_numeric(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip().replace(",", "").replace("₹", "").replace("Rs", "").replace("INR", "").replace("₹", "")
        text = text.strip()
        if not text or text.lower() in {"unknown", "na", "n/a"}:
            return None
        try:
            return float(text)
        except ValueError:
            return None
    return None


def _normalize_route(value: Any) -> str | None:
    if value is None:
        return None
    route = str(value).strip()
    if not route:
        return None
    normalized = route.lower()
    if normalized in {"unknown", "none", "null", "n/a"}:
        return "unknown"
    return normalized


class InteractionEngine:
    """Evaluate policies respecting dependencies and interactions."""

    def __init__(self, engine: PolicyEngine | None = None) -> None:
        self.engine = engine or PolicyEngine()

    def _apply_p001_gate(self, facts: dict[str, Any], results: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """If GeM is available and applicable, keep the route compliant and deactivate irrelevant non-GeM policies."""
        gem_avail = _flatten(facts.get("gem_availability"))
        gem_exception = _flatten(facts.get("gem_exception_valid"))
        route = _normalize_route(_flatten(facts.get("procurement_route")))

        p001 = next((r for r in results if r["policy_id"] == "P001"), None)
        if p001 is None:
            return results

        if gem_avail is True and gem_exception is not True:
            for r in results:
                if r["policy_id"] == "P001":
                    if route in (None, "unknown"):
                        r["status"] = "REVIEW_REQUIRED"
                        r["explanation"] = "GeM availability is present but routing status is unclear; obtain explicit route confirmation."
                    elif route == "gem":
                        r["status"] = "PASS"
                        r["explanation"] = "GeM procurement route is compliant with mandatory GeM applicability."
                    continue
                if r["policy_id"] in ("P002", "P003", "P005", "P006", "P007", "P008"):
                    if route in (None, "unknown", "gem"):
                        r["status"] = "NOT_APPLICABLE"
                        r["explanation"] = "Route is already compliant through GeM; this non-GeM policy is not applicable."
                    elif route not in (None, "gem", "unknown"):
                        if r["status"] == "PASS":
                            r["status"] = "FAIL"
                            r["explanation"] = (
                                "Outside-GeM procurement route blocked: GeM mandatory (P001) "
                                "without valid exception."
                            )
            return results

        return results

    def _apply_p004_value_adjustment(self, facts: dict[str, Any]) -> dict[str, Any]:
        """Adjust effective amount if splitting detected."""
        adjusted = dict(facts)
        related = _flatten(facts.get("related_procurement_present"))
        combined = _coerce_numeric(_flatten(facts.get("effective_combined_value")))
        amount = _coerce_numeric(_flatten(facts.get("amount")))
        splitting = _flatten(facts.get("splitting_intent_indicator"))

        if related is True and combined is not None and amount is not None and splitting is True:
            if combined > amount:
                if isinstance(adjusted.get("amount"), dict):
                    adjusted["amount"] = {**adjusted["amount"], "value": int(combined)}
                else:
                    adjusted["amount"] = int(combined)
                adjusted["effective_amount_adjusted"] = True
        return adjusted

    def _select_procurement_route(self, facts: dict[str, Any], results: list[dict[str, Any]]) -> str:
        amount = _coerce_numeric(_flatten(facts.get("amount"))) or 0.0
        thresholds = self.engine.thresholds
        route = _normalize_route(_flatten(facts.get("procurement_route")))
        tender_mode = _flatten(facts.get("tender_mode"))
        gem_avail = _flatten(facts.get("gem_availability"))
        gem_exception = _flatten(facts.get("gem_exception_valid"))
        purchase_committee_formed = _flatten(facts.get("purchase_committee_formed"))
        purchase_committee_approval = _flatten(facts.get("purchase_committee_approval"))
        proprietary = _flatten(facts.get("proprietary_status"))
        single_source = _flatten(facts.get("single_source_justification"))

        if route and route != "unknown":
            return str(route)

        if gem_avail is True and gem_exception is not True:
            return "gem"

        if tender_mode == "single" or (proprietary is True and single_source is True):
            return "single_tender"
        if tender_mode == "limited":
            return "limited_tender"
        if tender_mode == "open":
            return "open_tender"

        if purchase_committee_formed is True or purchase_committee_approval is True:
            return "purchase_committee"

        direct_limit = thresholds.get("direct_purchase_limit", {}).get("value", 25000)
        pc_ceiling = thresholds.get("purchase_committee_ceiling", {}).get("value", 250000)
        open_threshold = thresholds.get("open_tender_threshold", {}).get("value", 2500000)

        if amount <= direct_limit:
            return "direct_purchase"
        if amount <= pc_ceiling:
            return "purchase_committee"
        if amount >= open_threshold:
            return "open_tender"
        return "standard_bidding"

    def _route_policy_scope(self, facts: dict[str, Any], route: str | None) -> list[str]:
        route_name = _normalize_route(route)
        amount = _coerce_numeric(_flatten(facts.get("amount")))
        direct_limit = self.engine.thresholds.get("direct_purchase_limit", {}).get("value", 25000)
        pc_ceiling = self.engine.thresholds.get("purchase_committee_ceiling", {}).get("value", 250000)

        gem_avail = _flatten(facts.get("gem_availability"))
        gem_exception = _flatten(facts.get("gem_exception_valid"))
        if gem_avail is True and gem_exception is not True:
            return ["P001"]

        if route_name == "gem":
            return ["P001"]
        if route_name == "direct_purchase":
            if amount is not None and amount > direct_limit:
                return ["P002", "P003"]
            return ["P002"]
        if route_name == "purchase_committee":
            return ["P002", "P003"]
        if route_name == "single_tender":
            return ["P008"]
        if route_name == "limited_tender":
            return ["P007"]
        if route_name == "open_tender":
            return ["P005", "P006", "P009", "P010"]
        if route_name == "standard_bidding":
            return ["P005", "P006", "P007", "P008", "P009", "P010"]
        if amount is not None and amount > pc_ceiling:
            return ["P005", "P006", "P007", "P008", "P009", "P010"]
        if amount is not None and amount > direct_limit:
            return ["P002", "P003"]
        return ["P002"]

    def evaluate(
        self,
        facts: dict[str, Any],
        evidence: list[dict[str, Any]] | None = None,
        *,
        domain: str = "procurement",
    ) -> dict[str, Any]:
        adjusted_facts = self._apply_p004_value_adjustment(facts)

        route = _normalize_route(_flatten(adjusted_facts.get("procurement_route")))
        if route in (None, "unknown"):
            route = self._select_procurement_route(adjusted_facts, [])

        applicable_ids = self._route_policy_scope(adjusted_facts, route)
        results = self.engine.evaluate_all(adjusted_facts, evidence, domain=domain, policy_ids=applicable_ids)
        results = self._apply_p001_gate(adjusted_facts, results)
        applicable = [r["policy_id"] for r in results if r["status"] != "NOT_APPLICABLE"]

        return {
            "policy_results": results,
            "applicable_policies": applicable,
            "procurement_route": route,
            "facts_used": adjusted_facts,
            "interaction_notes": [
                "P001 gates outside-GeM routes",
                "P004 may adjust effective amount",
                "P005–P008 select bidding mode by value band",
                "P009/P010 overlay procedural requirements",
            ],
        }
