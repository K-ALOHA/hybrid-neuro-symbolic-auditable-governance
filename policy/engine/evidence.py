"""Evidence model — facts vs supporting evidence with conflict detection."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EvidenceStatus(str, Enum):
    VERIFIED = "VERIFIED"
    UNVERIFIED = "UNVERIFIED"
    CONFLICTING = "CONFLICTING"
    MISSING = "MISSING"


@dataclass
class Evidence:
    evidence_id: str
    type: str
    claim: str
    value: Any
    source: str
    status: EvidenceStatus = EvidenceStatus.UNVERIFIED

    def to_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "type": self.type,
            "claim": self.claim,
            "value": self.value,
            "source": self.source,
            "status": self.status.value,
        }


@dataclass
class EvidenceBundle:
    """Collection of evidence items keyed by claim/fact name."""

    items: list[Evidence] = field(default_factory=list)
    _claim_aliases: dict[str, set[str]] = field(
        default_factory=lambda: {
            "gem_catalogue_availability_confirmation": {
                "gem_availability",
                "gem_catalogue_availability_confirmation",
            }
        }
    )

    def add(self, evidence: Evidence) -> None:
        self.items.append(evidence)

    def by_claim(self, claim: str) -> list[Evidence]:
        aliases = self._claim_aliases.get(claim, {claim})
        return [e for e in self.items if e.claim == claim or e.claim in aliases or e.type in aliases]

    def status_for_claim(self, claim: str) -> EvidenceStatus:
        related = self.by_claim(claim)
        if not related:
            return EvidenceStatus.MISSING
        statuses = {e.status for e in related}
        if EvidenceStatus.CONFLICTING in statuses:
            return EvidenceStatus.CONFLICTING
        if EvidenceStatus.MISSING in statuses and len(related) == 1:
            return EvidenceStatus.MISSING
        if all(s == EvidenceStatus.VERIFIED for s in statuses):
            return EvidenceStatus.VERIFIED
        if any(s == EvidenceStatus.UNVERIFIED for s in statuses):
            return EvidenceStatus.UNVERIFIED
        return EvidenceStatus.UNVERIFIED

    def detect_conflicts(self) -> list[dict[str, Any]]:
        """Flag claims with contradictory verified/unverified values."""
        by_claim: dict[str, list[Evidence]] = {}
        for e in self.items:
            by_claim.setdefault(e.claim, []).append(e)

        conflicts: list[dict[str, Any]] = []
        for claim, evs in by_claim.items():
            values = {str(e.value) for e in evs if e.value is not None}
            if len(values) > 1:
                for e in evs:
                    e.status = EvidenceStatus.CONFLICTING
                conflicts.append(
                    {
                        "claim": claim,
                        "values": list(values),
                        "evidence_ids": [e.evidence_id for e in evs],
                    }
                )
        return conflicts

    def to_dict(self) -> dict[str, Any]:
        return {"items": [e.to_dict() for e in self.items]}


def build_evidence_from_input(
    evidence_input: list[dict[str, Any]] | None,
) -> EvidenceBundle:
    bundle = EvidenceBundle()
    if not evidence_input:
        return bundle
    for idx, raw in enumerate(evidence_input):
        status_str = raw.get("status", "UNVERIFIED")
        try:
            status = EvidenceStatus(status_str)
        except ValueError:
            status = EvidenceStatus.UNVERIFIED
        bundle.add(
            Evidence(
                evidence_id=raw.get("evidence_id", f"EV-{idx:04d}"),
                type=raw.get("type", "document"),
                claim=raw.get("claim", raw.get("type", "unknown")),
                value=raw.get("value"),
                source=raw.get("source", "user_provided"),
                status=status,
            )
        )
    bundle.detect_conflicts()
    return bundle


def evidence_status_map(bundle: EvidenceBundle) -> dict[str, str]:
    claims = {e.claim for e in bundle.items}
    return {c: bundle.status_for_claim(c).value for c in claims}
