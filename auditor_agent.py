"""
Auditor Agent — immutable governance audit trail for all validations and decisions.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from audit_store import get_audit_store

EventStatus = Literal["INFO", "PASS", "FAIL", "WARN", "DECISION", "SYS"]


@dataclass
class TrailEntry:
    """Single line in the governance audit trail."""

    sequence: int
    timestamp: str
    phase: str
    event_type: str
    status: EventStatus
    message: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "sequence": self.sequence,
            "timestamp": self.timestamp,
            "phase": self.phase,
            "event_type": self.event_type,
            "status": self.status,
            "message": self.message,
            "details": self.details,
        }


@dataclass
class AuditRecord:
    audit_id: str
    started_at: str
    completed_at: str
    request_preview: str
    trail: list[TrailEntry] = field(default_factory=list)
    final_decision: dict[str, Any] = field(default_factory=dict)
    validation_summary: dict[str, Any] = field(default_factory=dict)
    merkle_root: str = ""
    integrity_ok: bool = False
    attestation: str = "PENDING"
    retention_years: int = 7

    def to_output(self) -> dict[str, Any]:
        return {
            "audit_id": self.audit_id,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "request_preview": self.request_preview,
            "trail": [e.to_dict() for e in self.trail],
            "trail_count": len(self.trail),
            "final_decision": self.final_decision,
            "validation_summary": self.validation_summary,
            "merkle_root": self.merkle_root,
            "integrity_ok": self.integrity_ok,
            "attestation": self.attestation,
            "retention_years": self.retention_years,
            "findings": self._findings(),
        }

    def _findings(self) -> list[str]:
        findings: list[str] = []
        if not self.integrity_ok:
            findings.append("Audit chain flagged — review required before disbursement.")
        fails = [e for e in self.trail if e.status == "FAIL"]
        if fails:
            findings.append(f"{len(fails)} validation(s) recorded as FAIL in immutable log.")
        if self.final_decision.get("decision"):
            findings.append(
                f"Final decision sealed: {self.final_decision['decision']} "
                f"({self.final_decision.get('risk_level', '—')} risk)."
            )
        return findings or ["Governance audit trail complete — no anomalies detected."]


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " UTC"


def _merkle(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return f"0x{digest[:16]}…{digest[-8:]}"


class AuditorAgent:
    """Records validations, timestamps, and final decisions into an audit trail."""

    def record(
        self,
        request_text: str,
        *,
        neural: dict[str, Any],
        governor: dict[str, Any],
        decision: dict[str, Any],
        parsed: dict[str, Any] | None = None,
        policy_evaluation: dict[str, Any] | None = None,
        evidence: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        started = _ts()
        audit_id = f"AUD-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')[:19]}"
        record = AuditRecord(
            audit_id=audit_id,
            started_at=started,
            completed_at="",
            request_preview=(request_text[:120] + "…") if len(request_text) > 120 else request_text,
        )
        seq = 0

        def add(
            phase: str,
            event_type: str,
            status: EventStatus,
            message: str,
            **details: Any,
        ) -> None:
            nonlocal seq
            seq += 1
            record.trail.append(
                TrailEntry(
                    sequence=seq,
                    timestamp=_ts(),
                    phase=phase,
                    event_type=event_type,
                    status=status,
                    message=message,
                    details=dict(details) if details else {},
                )
            )

        add("AUDITOR", "PIPELINE_START", "SYS", f"Governance audit initiated — id={audit_id}")
        add(
            "AUDITOR",
            "REQUEST_CAPTURED",
            "INFO",
            f"Finance request captured ({len(request_text)} characters)",
            preview=record.request_preview,
        )

        # Neural validations
        ext = neural.get("extraction", neural)
        add(
            "NEURAL",
            "EXTRACTION",
            "INFO",
            "Neural Agent structured extraction completed",
            amount=ext.get("amount"),
            department=ext.get("department"),
            vendor=ext.get("vendor"),
        )
        conf = neural.get("confidence", 0)
        conf_status: EventStatus = "PASS" if conf >= 0.65 else "WARN"
        add(
            "NEURAL",
            "CONFIDENCE_CHECK",
            conf_status,
            f"Extraction confidence {conf:.1%} "
            f"({'meets' if conf >= 0.65 else 'below'} autonomous threshold 65%)",
            confidence=conf,
        )

        for field_name, label in (
            ("amount", "Amount"),
            ("department", "Department"),
            ("vendor", "Vendor"),
        ):
            val = ext.get(field_name)
            ok = val not in (None, 0, "Unknown", "")
            add(
                "NEURAL",
                f"FIELD_{field_name.upper()}",
                "PASS" if ok else "FAIL",
                f"{label} validation: {val if ok else 'missing or unresolved'}",
            )

        # Governor rule validations
        rules = governor.get("rules", [])
        add(
            "GOVERNOR",
            "RULE_ENGINE",
            "INFO",
            f"Governor Agent evaluated {len(rules)} enterprise rules",
            passed=governor.get("passed_count"),
            total=governor.get("total_rules"),
        )
        for rule in rules:
            status: EventStatus = "PASS" if rule.get("status") == "PASS" else "FAIL"
            add(
                "GOVERNOR",
                rule.get("rule_id", "RULE"),
                status,
                f"[{rule.get('severity', 'hard').upper()}] {rule.get('rule_name')}: "
                f"{rule.get('reason', '')}",
                rule_name=rule.get("rule_name"),
                severity=rule.get("severity"),
            )

        gov_ok = governor.get("policy_ok", False)
        add(
            "GOVERNOR",
            "POLICY_SUMMARY",
            "PASS" if gov_ok else "WARN",
            governor.get("summary", "Governance evaluation complete"),
            policy_ok=gov_ok,
            proof_id=governor.get("symbolic_proof_id"),
        )

        # Final decision (sealed)
        outcome = decision.get("decision", "UNKNOWN")
        record.final_decision = {
            "decision": outcome,
            "risk_level": decision.get("risk_level"),
            "explanation": decision.get("explanation"),
            "trace_id": decision.get("trace_id"),
            "hard_failures": decision.get("hard_failures", []),
            "soft_failures": decision.get("soft_failures", []),
            "amount": decision.get("amount"),
            "department": decision.get("department"),
            "vendor": decision.get("vendor"),
            "sealed_at": _ts(),
        }
        dec_status: EventStatus = (
            "PASS" if outcome == "APPROVE" else "WARN" if outcome == "ESCALATE" else "FAIL"
        )
        add(
            "DECISION",
            "FINAL_VERDICT",
            "DECISION",
            f"Decision Controller outcome: {outcome} — {decision.get('risk_level')} risk",
            **record.final_decision,
        )
        add(
            "DECISION",
            "EXPLANATION",
            "INFO",
            decision.get("explanation", "No explanation recorded."),
        )

        # Integrity & attestation
        hard_rule_ids = {
            r.get("rule_id")
            for r in rules
            if r.get("severity") == "hard" and r.get("status") == "FAIL"
        }
        hard_fails = sum(
            1
            for e in record.trail
            if e.status == "FAIL" and e.phase == "GOVERNOR" and e.event_type in hard_rule_ids
        )
        record.validation_summary = {
            "neural_fields_valid": sum(
                1 for e in record.trail
                if e.event_type.startswith("FIELD_") and e.status == "PASS"
            ),
            "governor_rules_passed": governor.get("passed_count", 0),
            "governor_rules_total": governor.get("total_rules", 0),
            "hard_rule_failures": hard_fails,
            "final_decision": outcome,
        }
        record.integrity_ok = (
            ext.get("amount", 0) > 0
            and hard_fails == 0
            and outcome != "REJECT"
        )
        record.merkle_root = _merkle(
            {
                "audit_id": audit_id,
                "trail": [e.to_dict() for e in record.trail],
                "final_decision": record.final_decision,
            }
        )
        record.attestation = (
            "AUDITOR_SEALED" if record.integrity_ok else "AUDITOR_REVIEW_REQUIRED"
        )
        record.completed_at = _ts()

        add(
            "AUDITOR",
            "MERKLE_ANCHOR",
            "INFO",
            f"Tamper-evident root computed: {record.merkle_root}",
        )
        add(
            "AUDITOR",
            "ATTESTATION",
            "PASS" if record.integrity_ok else "WARN",
            f"Attestation status: {record.attestation}",
            retention_years=record.retention_years,
        )
        add("AUDITOR", "PIPELINE_COMPLETE", "SYS", "Governance audit trail sealed")

        output = record.to_output()
        persistent_payload = {
            "timestamp": record.completed_at,
            "audit_id": record.audit_id,
            "trace_id": output.get("final_decision", {}).get("trace_id"),
            "input": request_text,
            "input_request": request_text,
            "extracted_facts": neural.get("facts", ext),
            "extracted_entities": neural.get("entities", []),
            "extraction": ext,
            "policies_evaluated": governor.get("rules_fired", []),
            "policy_results": governor.get("policy_results", []),
            "evidence": evidence or [],
            "procurement_route": decision.get("procurement_route") or governor.get("procurement_route"),
            "final_decision": output.get("final_decision", {}).get("decision"),
            "decision_payload": output.get("final_decision", {}),
            "rationale": decision.get("explanation"),
            "source_references": [
                r.get("source_reference") for r in governor.get("policy_results", [])
                if r.get("source_reference")
            ],
            "validation_results": governor.get("rules", []),
            "risk_level": output.get("final_decision", {}).get("risk_level"),
            "governance_summary": output.get("validation_summary", {}),
            "attestation": output.get("attestation"),
            "merkle_root": output.get("merkle_root"),
        }
        persisted = get_audit_store().append(persistent_payload)
        output["persistent_record_hash"] = persisted.get("record_hash")
        output["persistent_prev_hash"] = persisted.get("prev_hash")
        output["persistent_store_path"] = str(get_audit_store().path)
        return output


def render_audit_trail_html(auditor_output: dict[str, Any], *, max_lines: int = 50) -> str:
    """Professional terminal-style governance audit trail."""
    trail = auditor_output.get("trail", [])
    if not trail:
        return (
            '<div class="audit-trail-panel empty">'
            '<div class="audit-trail-header"><span>◈ Governance Audit Trail</span></div>'
            '<p class="audit-trail-empty">No audit events recorded. Run the governance pipeline.</p>'
            "</div>"
        )

    audit_id = auditor_output.get("audit_id", "—")
    attestation = auditor_output.get("attestation", "PENDING")
    merkle = auditor_output.get("merkle_root", "—")
    final = auditor_output.get("final_decision", {})
    decision_label = final.get("decision", "—")
    risk = final.get("risk_level", "—")

    lines_html = ""
    for entry in trail[:max_lines]:
        seq = entry.get("sequence", 0)
        ts = entry.get("timestamp", "")
        phase = entry.get("phase", "")
        status = entry.get("status", "INFO").lower()
        msg = entry.get("message", "")
        lines_html += f"""
        <div class="audit-line status-{status}">
            <span class="audit-seq">{seq:03d}</span>
            <span class="audit-ts">{ts}</span>
            <span class="audit-phase">{phase}</span>
            <span class="audit-status">{entry.get('status', 'INFO')}</span>
            <span class="audit-msg">{msg}</span>
        </div>
        """

    att_css = "sealed" if "SEALED" in attestation else "review"
    dec_css = decision_label.lower() if decision_label else "unknown"

    return f"""
    <div class="audit-trail-panel">
        <div class="audit-trail-header">
            <span class="audit-trail-title">◈ Governance Audit Trail</span>
            <span class="audit-trail-meta">ID {audit_id}</span>
        </div>
        <div class="audit-trail-summary">
            <div class="audit-summary-chip decision-{dec_css}">
                <span class="chip-label">Final Decision</span>
                <span class="chip-value">{decision_label}</span>
            </div>
            <div class="audit-summary-chip">
                <span class="chip-label">Risk</span>
                <span class="chip-value">{risk}</span>
            </div>
            <div class="audit-summary-chip attestation-{att_css}">
                <span class="chip-label">Attestation</span>
                <span class="chip-value">{attestation}</span>
            </div>
            <div class="audit-summary-chip">
                <span class="chip-label">Merkle Root</span>
                <span class="chip-value mono">{merkle}</span>
            </div>
            <div class="audit-summary-chip">
                <span class="chip-label">Events</span>
                <span class="chip-value">{auditor_output.get('trail_count', len(trail))}</span>
            </div>
        </div>
        <div class="audit-trail-console">
            <div class="audit-console-bar">
                <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
                <span class="console-title">hns-mag-audit.log</span>
            </div>
            <div class="audit-trail-body">{lines_html}</div>
        </div>
    </div>
    """
