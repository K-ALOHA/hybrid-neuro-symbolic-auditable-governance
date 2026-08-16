"""Baseline evaluators: LLM-only, RAG+LLM, Symbolic-only, Neuro-Symbolic."""

from __future__ import annotations

import time
from typing import Any, Protocol

from pipeline import GovernancePipeline
from policy.engine.interaction_engine import InteractionEngine
from policy.facts import unwrap


class BaselineEvaluator(Protocol):
    name: str
    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]: ...


class NeuroSymbolicBaseline:
    name = "Neuro-Symbolic"

    def __init__(self) -> None:
        self.pipeline = GovernancePipeline()

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        t0 = time.perf_counter()
        text = scenario_input["input"]["request_text"]
        evidence = scenario_input.get("evidence")
        result = self.pipeline.run(text, evidence=evidence)
        ms = (time.perf_counter() - t0) * 1000
        dec = result["decision"]
        gov = result["governor"]
        return {
            "system": self.name,
            "final_decision": dec.get("decision"),
            "legacy_decision": dec.get("legacy_decision"),
            "procurement_route": dec.get("procurement_route") or gov.get("procurement_route"),
            "applicable_policies": gov.get("applicable_policies", []),
            "policy_results": gov.get("policy_results", []),
            "latency_ms": ms,
            "unsupported_decision": False,
        }


class SymbolicOnlyBaseline:
    name = "Symbolic-only"

    def __init__(self) -> None:
        self.engine = InteractionEngine()

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        t0 = time.perf_counter()
        ctx = scenario_input.get("context", {})
        facts = ctx.get("facts", {})
        if not facts:
            facts = {"amount": ctx.get("amount"), "gem_availability": ctx.get("gem_availability")}
        evidence = scenario_input.get("evidence")
        out = self.engine.evaluate(facts, evidence, domain="procurement")
        ms = (time.perf_counter() - t0) * 1000
        fails = [r["policy_id"] for r in out["policy_results"] if r["status"] == "FAIL"]
        unknown = [r["policy_id"] for r in out["policy_results"] if r["status"] == "UNKNOWN"]
        if fails:
            decision = "REJECT"
        elif unknown:
            decision = "INSUFFICIENT_EVIDENCE"
        else:
            decision = "PROCEED"
        return {
            "system": self.name,
            "final_decision": decision,
            "procurement_route": out.get("procurement_route"),
            "applicable_policies": out.get("applicable_policies", []),
            "policy_results": out.get("policy_results", []),
            "latency_ms": ms,
            "unsupported_decision": False,
        }


class LLMOnlyBaseline:
    """Heuristic stub — no LLM API; uses keyword rules to simulate LLM-only (for reproducibility)."""

    name = "LLM-only"

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        t0 = time.perf_counter()
        text = scenario_input["input"]["request_text"].lower()
        if "debarred" in text or "split" in text and "bypass" in text:
            decision = "REJECT"
        elif "without" in text and ("approval" in text or "certificate" in text):
            decision = "REJECT"
        elif "gem" in text and "outside" in text:
            decision = "REJECT"
        else:
            decision = "PROCEED"
        ms = (time.perf_counter() - t0) * 1000
        return {
            "system": self.name,
            "final_decision": decision,
            "procurement_route": "unknown",
            "applicable_policies": [],
            "policy_results": [],
            "latency_ms": ms,
            "unsupported_decision": True,
        }


class RAGLLMBaseline:
    """Heuristic RAG stub — retrieves policy IDs from text keywords."""

    name = "RAG+LLM"

    POLICY_KEYWORDS = {
        "P001": ["gem"],
        "P002": ["direct purchase", "without quotation"],
        "P003": ["purchase committee"],
        "P004": ["split", "related procurement"],
        "P006": ["open tender"],
        "P007": ["limited tender"],
        "P008": ["single tender", "proprietary", "sole source"],
        "P009": ["e-publish", "cppp"],
        "P010": ["e-procurement"],
        "P011": ["gemar", "pts", "outside gem"],
    }

    def evaluate(self, scenario_input: dict[str, Any]) -> dict[str, Any]:
        t0 = time.perf_counter()
        text = scenario_input["input"]["request_text"].lower()
        policies = [pid for pid, kws in self.POLICY_KEYWORDS.items() if any(k in text for k in kws)]
        if "without" in text and "approval" in text:
            decision = "REJECT"
        elif not policies:
            decision = "PROCEED"
        elif "split" in text:
            decision = "REJECT"
        else:
            decision = "PROCEED"
        ms = (time.perf_counter() - t0) * 1000
        return {
            "system": self.name,
            "final_decision": decision,
            "procurement_route": "unknown",
            "applicable_policies": policies,
            "policy_results": [],
            "latency_ms": ms,
            "unsupported_decision": True,
        }


def get_all_baselines() -> list[Any]:
    return [
        LLMOnlyBaseline(),
        RAGLLMBaseline(),
        SymbolicOnlyBaseline(),
        NeuroSymbolicBaseline(),
    ]
