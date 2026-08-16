"""Ablation study runners."""

from __future__ import annotations

from typing import Any

from benchmark.evaluation.baselines import NeuroSymbolicBaseline
from pipeline import GovernancePipeline
from policy.engine.interaction_engine import InteractionEngine
from policy.engine.policy_engine import PolicyEngine


class AblationNeuroSymbolic:
    """Full system reference."""

    name = "Full"

    def __init__(self) -> None:
        self._base = NeuroSymbolicBaseline()

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        return self._base.evaluate(scenario_input)


class AblationNoSymbolicVerification:
    name = "A: No Symbolic Verification"

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        out = NeuroSymbolicBaseline().evaluate(scenario_input)
        out["final_decision"] = "PROCEED"
        out["unsupported_decision"] = True
        return out


class AblationNoEvidenceChecking:
    name = "B: No Evidence Checking"

    def __init__(self) -> None:
        self.engine = PolicyEngine()

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        from neural_agent import NeuralAgent
        neural = NeuralAgent().process(scenario_input["input"]["request_text"])
        facts = neural.get("facts", {})
        results = self.engine.evaluate_all(facts, evidence=None, domain="procurement")
        fails = [r["policy_id"] for r in results if r["status"] == "FAIL"]
        decision = "REJECT" if fails else "PROCEED"
        return {
            "system": self.name,
            "final_decision": decision,
            "applicable_policies": [r["policy_id"] for r in results],
            "policy_results": results,
            "latency_ms": 0,
            "unsupported_decision": False,
        }


class AblationNoContextHistory:
    name = "C: No Context/History"

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        inp = dict(scenario_input)
        ctx = dict(inp.get("context", {}))
        ctx.pop("procurement_history", None)
        inp["context"] = ctx
        text = inp["input"]["request_text"]
        if "related procurement" in text.lower():
            text = text.lower().replace("related procurement present", "")
            inp["input"] = {"request_text": text}
        return NeuroSymbolicBaseline().evaluate(inp)


class AblationNoPolicyInteraction:
    name = "D: No Policy Interaction"

    def __init__(self) -> None:
        self.engine = PolicyEngine()

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        from neural_agent import NeuralAgent
        neural = NeuralAgent().process(scenario_input["input"]["request_text"])
        facts = neural.get("facts", {})
        evidence = scenario_input.get("evidence")
        results = self.engine.evaluate_all(facts, evidence, domain="procurement")
        fails = [r["policy_id"] for r in results if r["status"] == "FAIL"]
        unknown = [r["policy_id"] for r in results if r["status"] == "UNKNOWN"]
        if fails:
            d = "REJECT"
        elif unknown:
            d = "INSUFFICIENT_EVIDENCE"
        else:
            d = "PROCEED"
        return {
            "system": self.name,
            "final_decision": d,
            "applicable_policies": [r["policy_id"] for r in results if r["status"] != "NOT_APPLICABLE"],
            "policy_results": results,
            "procurement_route": "unknown",
            "latency_ms": 0,
            "unsupported_decision": False,
        }


def get_ablation_runners() -> list[Any]:
    return [
        AblationNeuroSymbolic(),
        AblationNoSymbolicVerification(),
        AblationNoEvidenceChecking(),
        AblationNoContextHistory(),
        AblationNoPolicyInteraction(),
    ]
