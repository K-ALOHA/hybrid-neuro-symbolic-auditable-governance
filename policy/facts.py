"""Structured fact schema for neural extraction layer."""

from __future__ import annotations

from typing import Any


def wrap_fact(
    value: Any,
    *,
    confidence: float = 0.0,
    extraction_method: str = "regex",
    source_span: str | None = None,
) -> dict[str, Any]:
    if value is None or (isinstance(value, str) and value.upper() in ("", "UNKNOWN")):
        return {
            "value": "UNKNOWN",
            "confidence": 0.0,
            "extraction_method": extraction_method,
            "source_span": source_span,
        }
    return {
        "value": value,
        "confidence": confidence,
        "extraction_method": extraction_method,
        "source_span": source_span,
    }


def unwrap(value: Any) -> Any:
    if isinstance(value, dict) and "value" in value:
        v = value["value"]
        if isinstance(v, str) and v.upper() == "UNKNOWN":
            return None
        return v
    return value


def is_procurement_request(text: str) -> bool:
    text_l = text.lower()
    keywords = (
        "procurement", "purchase", "tender", "gem", "quotation", "bid",
        "purchase committee", "e-procurement", "e-publish", "requisition",
        "supplier", "vendor", "goods", "ltc", "nit", "pac",
    )
    return any(k in text_l for k in keywords)
