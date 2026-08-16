"""Symbolic condition evaluator — never collapses UNKNOWN to FALSE."""

from __future__ import annotations

import re
from typing import Any, Literal

ConditionValue = Literal["TRUE", "FALSE", "UNKNOWN"]


def _get_fact(ctx: dict[str, Any], name: str) -> Any:
    if name in ctx:
        return ctx[name]
    facts = ctx.get("facts", {})
    if name in facts:
        val = facts[name]
        if isinstance(val, dict):
            return val.get("value")
        return val
    return None


def _is_unknown(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, str) and val.upper() in ("UNKNOWN", "NULL", ""):
        return True
    return False


def _to_bool(val: Any) -> ConditionValue:
    if _is_unknown(val):
        return "UNKNOWN"
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, (int, float)):
        return "TRUE" if val else "FALSE"
    if isinstance(val, str):
        low = val.lower()
        if low in ("true", "yes", "1"):
            return "TRUE"
        if low in ("false", "no", "0"):
            return "FALSE"
    return "UNKNOWN"


def _compare(left: Any, op: str, right: Any) -> ConditionValue:
    if _is_unknown(left) or _is_unknown(right):
        return "UNKNOWN"
    try:
        if op == "==":
            return "TRUE" if left == right else "FALSE"
        if op == "!=":
            return "TRUE" if left != right else "FALSE"
        if op in (">", ">=", "<", "<="):
            lf, rf = float(left), float(right)
            if op == ">":
                return "TRUE" if lf > rf else "FALSE"
            if op == ">=":
                return "TRUE" if lf >= rf else "FALSE"
            if op == "<":
                return "TRUE" if lf < rf else "FALSE"
            if op == "<=":
                return "TRUE" if lf <= rf else "FALSE"
    except (TypeError, ValueError):
        return "UNKNOWN"
    return "UNKNOWN"


def _resolve_threshold(name: str, ctx: dict[str, Any]) -> Any:
    thresholds = ctx.get("thresholds", {})
    entry = thresholds.get(name, {})
    if isinstance(entry, dict):
        return entry.get("value")
    return entry


def _eval_simple(expr: str, ctx: dict[str, Any]) -> ConditionValue:
    expr = expr.strip()

    # compound AND/OR must be evaluated before a simple comparison regex, because the
    # simple regex will otherwise match only the leading comparison term and ignore the rest.
    if " AND " in expr:
        parts = [p.strip() for p in expr.split(" AND ")]
        results = [_eval_simple(p, ctx) for p in parts]
        if any(r == "FALSE" for r in results):
            return "FALSE"
        if any(r == "UNKNOWN" for r in results):
            return "UNKNOWN"
        return "TRUE"

    if " OR " in expr:
        parts = [p.strip() for p in expr.split(" OR ")]
        results = [_eval_simple(p, ctx) for p in parts]
        if any(r == "TRUE" for r in results):
            return "TRUE"
        if any(r == "UNKNOWN" for r in results):
            return "UNKNOWN"
        return "FALSE"

    # NOT covered_by(P002,P003)
    m = re.match(r"NOT\s+covered_by\(([^)]+)\)", expr, re.I)
    if m:
        ids = [x.strip() for x in m.group(1).split(",")]
        covered = any(ctx.get(f"policy_{pid}_applicable") for pid in ids)
        return "FALSE" if covered else "TRUE"

    # amount >= open_tender_threshold style, including quoted strings like "route != 'gem'"
    m = re.match(
        r"^([A-Za-z_][A-Za-z0-9_]*)\s*(>=|<=|>|<|==|!=)\s*(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z_][A-Za-z0-9_]*)|(\d+(?:\.\d+)?))$",
        expr,
    )
    if m:
        left_name, op = m.group(1), m.group(2)
        right_name = m.group(3) if m.group(3) is not None else m.group(4)
        if right_name is None:
            right_name = m.group(5) if m.group(5) is not None else m.group(6)
        left = _get_fact(ctx, left_name)
        if left_name in ctx.get("thresholds", {}):
            left = _resolve_threshold(left_name, ctx)
        right: Any = right_name
        if right_name is not None and right_name.replace(".", "").isdigit():
            right = float(right_name) if "." in right_name else int(right_name)
        elif isinstance(right_name, str) and right_name.lower() in ("true", "false"):
            right = right_name.lower() == "true"
        else:
            if isinstance(right_name, str):
                candidate = _get_fact(ctx, right_name)
                if candidate is not None:
                    right = candidate
                elif right_name in ctx.get("thresholds", {}):
                    right = _resolve_threshold(right_name, ctx)
        return _compare(left, op, right)

    # boolean fact
    val = _get_fact(ctx, expr)
    return _to_bool(val)


def evaluate_condition(expression: str, ctx: dict[str, Any]) -> ConditionValue:
    """Evaluate a policy condition expression against fact context."""
    try:
        return _eval_simple(expression, ctx)
    except Exception:
        return "UNKNOWN"


def all_conditions_true(results: list[ConditionValue]) -> ConditionValue:
    if not results:
        return "UNKNOWN"
    if any(r == "FALSE" for r in results):
        return "FALSE"
    if any(r == "UNKNOWN" for r in results):
        return "UNKNOWN"
    return "TRUE"
