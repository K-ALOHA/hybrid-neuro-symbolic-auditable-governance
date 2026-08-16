"""Load policy registry from JSON files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_REGISTRY_DIR = Path(__file__).resolve().parent.parent / "registry"


def registry_dir() -> Path:
    return _REGISTRY_DIR


def load_sources() -> dict[str, Any]:
    with (_REGISTRY_DIR / "sources.json").open(encoding="utf-8") as f:
        return json.load(f)


def load_policies() -> dict[str, Any]:
    with (_REGISTRY_DIR / "policies.json").open(encoding="utf-8") as f:
        return json.load(f)


def load_thresholds() -> dict[str, Any]:
    data = load_policies()
    return data.get("thresholds", {})


def get_policy(policy_id: str) -> dict[str, Any] | None:
    for p in load_policies().get("policies", []):
        if p.get("policy_id") == policy_id:
            return p
    return None


def all_policy_ids() -> list[str]:
    return [p["policy_id"] for p in load_policies().get("policies", [])]
