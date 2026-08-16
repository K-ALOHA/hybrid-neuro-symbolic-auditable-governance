"""
Hybrid Neuro-Symbolic Multi-Agent Framework
for Auditable Autonomous Governance — Demo Dashboard
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any

import pandas as pd
import streamlit as st

from auditor_agent import render_audit_trail_html
from audit_store import get_audit_store
from decision_controller import render_decision_html
from demo_scenarios import DEMO_SCENARIOS, get_scenario, id_from_title
from governor_agent import render_governance_dashboard_html, render_rule_cards_html
from neural_agent import render_extraction_html
from pipeline import GovernancePipeline
from performance_eval import evaluate_performance
from ui_theme import (
    THEME_CSS,
    compute_governance_score,
    infer_pipeline_state,
    render_governance_score_html,
    render_pipeline_tracker,
    render_section_header,
    render_status_badges_row,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="HNS-MAG | Auditable Autonomous Governance",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Enterprise dark theme
# ---------------------------------------------------------------------------
st.markdown(f"<style>{THEME_CSS}</style>", unsafe_allow_html=True)



# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
def _normalize_decision_context(decision: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(decision, dict):
        return {}

    ctx = decision.get("decision_context") or {}
    if isinstance(ctx, str):
        try:
            ctx = json.loads(ctx)
        except (TypeError, ValueError):
            ctx = {}
    if not isinstance(ctx, dict):
        ctx = {}

    normalized = dict(ctx)
    for key in (
        "procurement_route",
        "route_is_legal",
        "is_exception_route",
        "exception_route",
        "authority_required",
        "requires_authority_validation",
        "authority_verified",
        "conditional_approval_required",
        "policy_statuses",
        "evidence_sufficient",
        "route",
    ):
        if key not in normalized and key in decision:
            normalized[key] = decision.get(key)
    return normalized


def _render_html(markup: Any, *, fallback: str = "") -> None:
    if markup is None:
        if fallback:
            st.markdown(fallback, unsafe_allow_html=True)
        return

    rendered = markup if isinstance(markup, str) else str(markup)
    if not rendered.strip():
        if fallback:
            st.markdown(fallback, unsafe_allow_html=True)
        return

    st.markdown(rendered, unsafe_allow_html=True)


def _init_state() -> None:
    defaults: dict[str, Any] = {
        "audit_log": [],
        "neural": {"status": "idle", "output": None},
        "governor": {"status": "idle", "output": None},
        "auditor": {"status": "idle", "output": None},
        "decision": None,
        "last_request": "",
        "selected_scenario": DEMO_SCENARIOS[0].id,
        "pipeline_run": False,
        "view_mode": "Governance Dashboard",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _log(level: str, agent: str, message: str) -> None:
    entry = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "level": level,
        "agent": agent,
        "message": message,
    }
    st.session_state.audit_log.insert(0, entry)


def _timeline_html(logs: list[dict[str, Any]], max_items: int = 18) -> str:
    if not logs:
        return (
            '<div class="timeline-panel"><p style="color:#64748b;font-size:0.8rem;">'
            "No agent communication yet. Run the governance pipeline."
            "</p></div>"
        )

    relevant_agents = {"NEURAL", "GOVERNOR", "AUDITOR", "SYSTEM", "DECISION"}
    rows = [e for e in reversed(logs) if e.get("agent") in relevant_agents][-max_items:]

    def agent_label(raw: str) -> tuple[str, str]:
        if raw == "NEURAL":
            return "Proposer Agent", "proposer"
        if raw == "GOVERNOR":
            return "Governor Agent", "governor"
        if raw == "AUDITOR":
            return "Auditor Agent", "auditor"
        return raw.title() + " Agent", "system"

    cards = ""
    for e in rows:
        label, css = agent_label(e.get("agent", "SYSTEM"))
        ts = e.get("ts", "")
        msg = e.get("message", "")
        action = msg.split(" — ")[0] if " — " in msg else msg.split(".")[0]
        cards += f"""
        <div class="timeline-item {css}">
            <div class="timeline-head">
                <span class="timeline-agent">{label}</span>
                <span class="timeline-ts">[{ts}]</span>
            </div>
            <div class="timeline-action">{action}</div>
            <div class="timeline-msg">{msg}</div>
        </div>
        """
    return f'<div class="timeline-panel">{cards}</div>'


def _architecture_page_html() -> str:
    blocks = [
        ("User Input", "Entry", "Natural-language finance/procurement request submitted by business user."),
        ("Neural Agent", "Perception", "Extracts entities and intent using spaCy NER + fallback parsing."),
        ("Governor Agent", "Policy", "Runs symbolic controls: budget, vendor governance, CFO threshold, and compliance checks."),
        ("Decision Controller", "Decision", "Combines rule outcomes and risk into a final recommendation."),
        ("Auditor Agent", "Assurance", "Creates immutable-style audit trail, timestamps, and decision attestation."),
        ("Persistent Audit Store", "Retention", "Append-only hash-chained registry for long-term governance evidence."),
    ]
    cards = ""
    for idx, (title, tag, desc) in enumerate(blocks):
        cards += (
            '<div class="arch-card">'
            f'<div class="arch-card-head"><span class="arch-card-title">{title}</span>'
            f'<span class="arch-card-tag">{tag}</span></div>'
            f'<div class="arch-card-desc">{desc}</div>'
            "</div>"
        )
        if idx < len(blocks) - 1:
            cards += '<div class="arch-arrow">↓</div>'
    return f'<div class="arch-panel"><div class="arch-flow">{cards}</div></div>'


# ---------------------------------------------------------------------------
# Neuro-symbolic pipeline
# ---------------------------------------------------------------------------
_PIPELINE = GovernancePipeline()


def run_pipeline(request_text: str, *, progressive: bool = True) -> None:
    """Execute neuro-symbolic governance pipeline; updates session state in order."""
    st.session_state.pipeline_run = True
    st.session_state.last_request = request_text
    st.session_state.decision = None
    st.session_state.neural = {"status": "running", "output": None}
    st.session_state.governor = {"status": "idle", "output": None}
    st.session_state.auditor = {"status": "idle", "output": None}

    _log("sys", "SYSTEM", f"Pipeline initiated for request ({len(request_text)} chars).")

    try:
        if progressive:
            time.sleep(0.4)
        result = _PIPELINE.run(request_text)
        neural_out = result["neural"]
        gov_out = result["governor"]
        decision = result["decision"]
        aud_out = result["auditor"]
        ext = neural_out["extraction"]

        st.session_state.neural = {"status": "done", "output": neural_out}
        _log("ok", "NEURAL", f"Extracted amount={ext['amount']:,}, domain={neural_out.get('domain')}")
        _log("sys", "NEURAL", "Handoff to Governor — structured extraction for symbolic validation.")

        st.session_state.governor = {"status": "done" if gov_out["policy_ok"] else "blocked", "output": gov_out}
        _log("ok" if gov_out["policy_ok"] else "warn", "GOVERNOR", f"Governance {gov_out['summary']}")
        _log("sys", "GOVERNOR", "Handoff to Decision Controller — policy outcomes forwarded.")

        st.session_state.decision = decision
        _log("sys", "DECISION", f"{decision['decision']} — {decision['risk_level']} risk")

        st.session_state.auditor = {"status": "done", "output": aud_out}
        _log("ok" if aud_out["integrity_ok"] else "warn", "AUDITOR", f"Trail sealed — {aud_out['trail_count']} events")
    except Exception as exc:
        st.session_state.auditor = {"status": "blocked", "output": None}
        _log("warn", "SYSTEM", f"Pipeline error: {exc}")
        st.error(f"Pipeline execution failed: {exc}")


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------
STATUS_LABELS = {
    "idle": ("IDLE", "idle"),
    "running": ("PROCESSING", "running"),
    "done": ("COMPLETE", "done"),
    "blocked": ("BLOCKED", "blocked"),
}


def _status_html(status: str) -> str:
    label, css = STATUS_LABELS.get(status, ("UNKNOWN", "idle"))
    pulse = '<span class="pulse"></span>' if status == "running" else ""
    return f'<div class="agent-status {css}">{pulse}{label}</div>'


def _agent_card(
    css_class: str,
    icon: str,
    name: str,
    role: str,
    status: str,
    body_html: str,
) -> str:
    return f"""
    <div class="agent-card {css_class}">
        <div class="agent-icon">{icon}</div>
        <div class="agent-name">{name}</div>
        <div class="agent-role">{role}</div>
        {_status_html(status)}
        {body_html}
    </div>
    """


def _render_neural_body(data: dict[str, Any] | None, status: str) -> str:
    if status == "idle" or not data:
        return '<p style="color:#64748b;font-size:0.85rem;">Awaiting finance request…</p>'
    ext = data.get("extraction", data)
    dept = ext.get("department", "—")
    vendor = ext.get("vendor", "—") or "—"
    if len(vendor) > 22:
        vendor = vendor[:22] + "…"
    method = data.get("method", "unknown")
    entity_count = len(data.get("entities", []))
    input_quality = data.get("input_quality", "VALID")
    return f"""
    <div class="metric-pill"><span>Amount</span><span>₹{ext.get('amount', 0):,}</span></div>
    <div class="metric-pill"><span>Department</span><span>{dept}</span></div>
    <div class="metric-pill"><span>Vendor</span><span>{vendor}</span></div>
    <div class="metric-pill"><span>Confidence</span><span>{data.get('confidence', 0):.1%}</span></div>
    <div class="metric-pill"><span>Input Quality</span><span>{input_quality}</span></div>
    <div class="metric-pill"><span>Method</span><span>{method}</span></div>
    <div class="metric-pill"><span>Entities</span><span>{entity_count}</span></div>
    """

def _render_governor_body(data: dict[str, Any] | None, status: str) -> str:
    if status == "idle" or not data:
        return '<p style="color:#64748b;font-size:0.85rem;">Symbolic rule engine standby.</p>'
    passed = data.get("passed_count", 0)
    total = data.get("total_rules", 3)
    failed = [r["rule_name"] for r in data.get("rules", []) if r.get("status") == "FAIL"]
    failed_label = failed[0][:18] + "…" if failed and len(failed[0]) > 18 else (failed[0] if failed else "—")
    vendor_class = data.get("vendor_classification", "UNKNOWN")
    vendor_risk = data.get("vendor_risk_level", "MEDIUM")
    gov_sev = data.get("governance_severity", "INFO")
    gov_score = data.get("governance_score", 0)
    gov_rec = data.get("governance_recommendation", "Escalate")
    return f"""
    <div class="metric-pill"><span>Policy</span><span>{'PASS' if data['policy_ok'] else 'FAIL'}</span></div>
    <div class="metric-pill"><span>Rules</span><span>{passed}/{total} passed</span></div>
    <div class="metric-pill"><span>Blocked by</span><span>{failed_label}</span></div>
    <div class="metric-pill"><span>Vendor Gov</span><span>{vendor_class}</span></div>
    <div class="metric-pill"><span>Vendor Risk</span><span>{vendor_risk}</span></div>
    <div class="metric-pill"><span>Gov Severity</span><span>{gov_sev}</span></div>
    <div class="metric-pill"><span>Gov Score</span><span>{gov_score}/100</span></div>
    <div class="metric-pill"><span>Recommendation</span><span>{gov_rec}</span></div>
    <div class="metric-pill"><span>Proof ID</span><span>{data['symbolic_proof_id']}</span></div>
    """


def _render_auditor_body(data: dict[str, Any] | None, status: str) -> str:
    if status == "idle" or not data:
        return '<p style="color:#64748b;font-size:0.85rem;">Immutable audit chain ready.</p>'
    final = data.get("final_decision", {})
    return f"""
    <div class="metric-pill"><span>Events</span><span>{data.get('trail_count', 0)}</span></div>
    <div class="metric-pill"><span>Decision</span><span>{final.get('decision', '—')}</span></div>
    <div class="metric-pill"><span>Integrity</span><span>{'OK' if data.get('integrity_ok') else 'GAP'}</span></div>
    <div class="metric-pill"><span>Attestation</span><span>{str(data.get('attestation', '—'))[:20]}</span></div>
    """


def _render_architecture_strip() -> str:
    return """
    <div style="display:flex; flex-wrap:wrap; gap:0.5rem; margin-top:0.9rem; margin-bottom:1.2rem;">
        <span style="padding:0.38rem 0.7rem; border-radius:999px; background:rgba(56,189,248,0.10); border:1px solid rgba(56,189,248,0.25); color:#bae6fd; font-size:0.72rem; font-family:IBM Plex Mono, monospace; letter-spacing:0.08em; text-transform:uppercase;">Neural Interpretation</span>
        <span style="color:#94a3b8;">→</span>
        <span style="padding:0.38rem 0.7rem; border-radius:999px; background:rgba(129,140,248,0.10); border:1px solid rgba(129,140,248,0.25); color:#c4b5fd; font-size:0.72rem; font-family:IBM Plex Mono, monospace; letter-spacing:0.08em; text-transform:uppercase;">Symbolic Policy Verification</span>
        <span style="color:#94a3b8;">→</span>
        <span style="padding:0.38rem 0.7rem; border-radius:999px; background:rgba(52,211,153,0.10); border:1px solid rgba(52,211,153,0.25); color:#bbf7d0; font-size:0.72rem; font-family:IBM Plex Mono, monospace; letter-spacing:0.08em; text-transform:uppercase;">Decision Gate</span>
        <span style="color:#94a3b8;">→</span>
        <span style="padding:0.38rem 0.7rem; border-radius:999px; background:rgba(251,191,36,0.10); border:1px solid rgba(251,191,36,0.25); color:#fde68a; font-size:0.72rem; font-family:IBM Plex Mono, monospace; letter-spacing:0.08em; text-transform:uppercase;">Audit Trail</span>
    </div>
    """


def _render_research_benchmark_table() -> str:
    return """
    <div style="margin-top:1rem;">
        <table style="width:100%; border-collapse:collapse; color:#e2e8f0; font-size:0.9rem;">
            <thead>
                <tr style="border-bottom:1px solid rgba(148,163,184,0.25);">
                    <th align="left" style="padding:0.7rem 0.5rem; font-weight:600;">System</th>
                    <th align="center" style="padding:0.7rem 0.5rem; font-weight:600;">Policy F1</th>
                    <th align="center" style="padding:0.7rem 0.5rem; font-weight:600;">Route Accuracy</th>
                    <th align="center" style="padding:0.7rem 0.5rem; font-weight:600;">Decision Accuracy</th>
                </tr>
            </thead>
            <tbody>
                <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                    <td style="padding:0.7rem 0.5rem;">Neuro-Symbolic</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">1.0000</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.6667</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.4000</td>
                </tr>
                <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                    <td style="padding:0.7rem 0.5rem;">LLM-only</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.0000</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.0000</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.3333</td>
                </tr>
                <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                    <td style="padding:0.7rem 0.5rem;">RAG+LLM</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.8444</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.0000</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.3333</td>
                </tr>
                <tr>
                    <td style="padding:0.7rem 0.5rem;">Symbolic-only</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.2476</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.1333</td>
                    <td align="center" style="padding:0.7rem 0.5rem;">0.0000</td>
                </tr>
            </tbody>
        </table>
    </div>
    """


# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------
_init_state()

# Sidebar
with st.sidebar:
    st.markdown("### ◈ Control Plane")
    st.markdown(
        "<p style='color:#94a3b8;font-size:0.8rem;'>Demo mode — simulated "
        "neuro-symbolic agents for university presentation.</p>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("**View**")
    st.session_state.view_mode = st.radio(
        "Page",
        options=["Governance Dashboard", "System Architecture"],
        index=0 if st.session_state.get("view_mode", "Governance Dashboard") == "Governance Dashboard" else 1,
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("**Demo scenarios**")
    scenario_titles = [s.title for s in DEMO_SCENARIOS]
    current = get_scenario(st.session_state.get("selected_scenario", DEMO_SCENARIOS[0].id))
    default_idx = scenario_titles.index(current.title) if current else 0
    picked_title = st.selectbox(
        "Enterprise scenario",
        options=scenario_titles,
        index=default_idx,
        label_visibility="collapsed",
    )
    picked = get_scenario(id_from_title(picked_title))
    if picked and picked.id != st.session_state.get("selected_scenario"):
        st.session_state.selected_scenario = picked.id
        st.session_state.last_request = picked.request_text
        st.rerun()
    if picked:
        st.caption(picked.description)
        st.markdown(
            f'<span style="font-family:JetBrains Mono,monospace;font-size:0.68rem;'
            f'color:#34d399;padding:0.2rem 0.5rem;border-radius:6px;'
            f'background:rgba(52,211,153,0.12);">Expected: {picked.expected_outcome}</span>',
            unsafe_allow_html=True,
        )
    if st.button("Apply scenario to input", use_container_width=True) and picked:
        st.session_state.last_request = picked.request_text
        st.session_state.selected_scenario = picked.id
        st.rerun()

    st.markdown("---")
    show_raw = st.toggle("Show raw agent JSON", value=False)
    if st.button("Clear audit log", use_container_width=True):
        st.session_state.audit_log = []
        st.rerun()
    if st.button("Reset pipeline", use_container_width=True):
        for k in ("neural", "governor", "auditor"):
            st.session_state[k] = {"status": "idle", "output": None}
        st.session_state.decision = None
        st.session_state.pipeline_run = False
        st.session_state.selected_scenario = DEMO_SCENARIOS[0].id
        st.session_state.last_request = DEMO_SCENARIOS[0].request_text
        st.rerun()

    st.markdown("---")
    st.markdown("**Architecture**")
    st.markdown(
        """
        - 🧠 Neural — unstructured intent
        - ⚖️ Governor — symbolic policy
        - 🔐 Auditor — tamper-evident log
        """
    )

if st.session_state.get("view_mode") == "System Architecture":
    st.markdown('<p class="hero-eyebrow">System Design View</p>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title">Hybrid Neuro-Symbolic Governance Architecture</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-lead">End-to-end architecture pipeline for auditable autonomous governance, '
        "designed for enterprise compliance and university project presentations.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        render_section_header(
            "A1",
            "System Architecture Pipeline",
            "User input to persistent audit evidence across coordinated governance agents.",
        ),
        unsafe_allow_html=True,
    )
    st.markdown(_architecture_page_html(), unsafe_allow_html=True)
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.caption(
        "HNS-MAG Architecture View · Multi-Agent Neuro-Symbolic Governance "
        "· Screenshot-ready Presentation Layout"
    )
    st.stop()

# Shared agent state for header metrics
_n = st.session_state.neural
_g = st.session_state.governor
_a = st.session_state.auditor
_decision = st.session_state.decision
_pipeline_state = infer_pipeline_state(
    _n, _g, _a, st.session_state.pipeline_run
)
_score_data = compute_governance_score(
    neural=_n,
    governor=_g,
    auditor=_a,
    decision=_decision,
    pipeline_run=st.session_state.pipeline_run,
)

# Hero
col_h1, col_h2, col_h3 = st.columns([2.4, 1, 1])
with col_h1:
    st.markdown('<p class="hero-eyebrow">Research Governance Console</p>', unsafe_allow_html=True)
    st.markdown(
        '<h1 class="hero-title">Hybrid Neuro-Symbolic Governance</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-lead">Auditable autonomous decision-making through neural interpretation and symbolic policy enforcement.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(_render_architecture_strip(), unsafe_allow_html=True)
    st.markdown(
        render_status_badges_row(
            pipeline_state=_pipeline_state,
            decision=_decision,
        ),
        unsafe_allow_html=True,
    )
with col_h2:
    st.markdown(render_governance_score_html(_score_data), unsafe_allow_html=True)
with col_h3:
    st.markdown(
        f"""
        <div class="session-panel">
            <div class="session-label">Live Session</div>
            <div class="session-clock">{datetime.now().strftime('%H:%M:%S')}</div>
            <div class="session-meta">3 agents · Demo mode</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Input section
with st.container():
    st.markdown(
        render_section_header(
            "01",
            "Governance Request",
            "Submit a natural-language procurement or governance action for evaluation.",
        ),
        unsafe_allow_html=True,
    )
    recommended = get_scenario("missing_cfo_approval") or DEMO_SCENARIOS[0]
    st.caption(f"Recommended demonstration scenario: **{recommended.icon} {recommended.title}**")
    active_scenario = get_scenario(
        st.session_state.get("selected_scenario", DEMO_SCENARIOS[0].id)
    )
    default_text = (
        active_scenario.request_text
        if active_scenario
        else DEMO_SCENARIOS[0].request_text
    )
    request = st.text_area(
        "Describe the finance action (natural language)",
        value=st.session_state.last_request or default_text,
        height=100,
        placeholder="e.g. Authorize payroll bonus disbursement of $12,500 for Engineering…",
        label_visibility="collapsed",
    )
    if active_scenario:
        st.caption(
            f"Scenario: **{active_scenario.icon} {active_scenario.title}** — "
            f"expected outcome `{active_scenario.expected_outcome}`"
        )
    btn_col1, _, _ = st.columns([1, 2, 2])
    with btn_col1:
        run_clicked = st.button("▶ Run Governance Pipeline", type="primary", use_container_width=True)

if run_clicked:
    if not request.strip():
        st.warning("Please enter a finance request before running the pipeline.")
    else:
        progress = st.progress(0, text="Initializing governance pipeline…")
        run_pipeline(request.strip(), progressive=False)
        for pct, msg in (
            (25, "Neural Agent — intent extraction"),
            (55, "Governor Agent — symbolic policy check"),
            (80, "Auditor Agent — integrity attestation"),
            (100, "Final decision synthesized"),
        ):
            progress.progress(pct, text=msg)
            time.sleep(0.25)
        progress.empty()

_render_html(
    render_pipeline_tracker(
        st.session_state.neural,
        st.session_state.governor,
        st.session_state.auditor,
        animate=st.session_state.pipeline_run,
    ),
    fallback='<div class="timeline-panel"><p style="color:#64748b;font-size:0.8rem;">Pipeline tracker unavailable.</p></div>',
)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Three agent columns
st.markdown(
    render_section_header(
        "02",
        "Multi-Agent Orchestration Layer",
        "Neural extraction, symbolic policy validation, and audit attestation in parallel.",
    ),
    unsafe_allow_html=True,
)
n = st.session_state.neural
g = st.session_state.governor
a = st.session_state.auditor

c1, c2, c3 = st.columns(3)
with c1:
    _render_html(
        _agent_card(
            "neural",
            "🧠",
            "Neural Agent",
            "NLP extraction · structured JSON",
            n["status"],
            _render_neural_body(n.get("output"), n["status"]),
        ),
        fallback='<div class="agent-card neural"><p style="color:#64748b;font-size:0.85rem;">Neural agent unavailable.</p></div>',
    )
    if n.get("output"):
        _render_html(render_extraction_html(n["output"]))
    with st.expander("Neural — JSON output", expanded=False):
        if n.get("output"):
            extraction = n["output"].get("extraction", n["output"])
            st.code(json.dumps(extraction, indent=2), language="json")
            if n["output"].get("method_notes"):
                st.caption(" · ".join(n["output"]["method_notes"]))
        else:
            st.caption("No inference output yet.")

with c2:
    _render_html(
        _agent_card(
            "governor",
            "⚖️",
            "Governor Agent",
            "Enterprise rule validation",
            g["status"],
            _render_governor_body(g.get("output"), g["status"]),
        ),
        fallback='<div class="agent-card governor"><p style="color:#64748b;font-size:0.85rem;">Governor agent unavailable.</p></div>',
    )
    if g.get("output"):
        _render_html(render_rule_cards_html(g["output"]))
    with st.expander("Governor — JSON output", expanded=False):
        if g.get("output"):
            st.code(json.dumps(g["output"].get("rules", []), indent=2), language="json")
            if g["output"].get("violations"):
                st.markdown("**Violations**")
                for v in g["output"]["violations"]:
                    st.error(v)
        else:
            st.caption("Governor awaiting neural handoff.")

with c3:
    _render_html(
        _agent_card(
            "auditor",
            "🔐",
            "Auditor Agent",
            "Audit trail · tamper-evident log",
            a["status"],
            _render_auditor_body(a.get("output"), a["status"]),
        ),
        fallback='<div class="agent-card auditor"><p style="color:#64748b;font-size:0.85rem;">Auditor agent unavailable.</p></div>',
    )
    if a.get("output"):
        with st.expander("Auditor — sealed decision", expanded=False):
            st.json(a["output"].get("final_decision", {}))
    with st.expander("Auditor — findings", expanded=False):
        if a.get("output"):
            for f in a["output"].get("findings", []):
                st.info(f)
        else:
            st.caption("Auditor standing by.")

if show_raw and st.session_state.pipeline_run:
    with st.expander("Full pipeline state (debug)", expanded=False):
        st.json(
            {
                "neural": st.session_state.neural,
                "governor": st.session_state.governor,
                "auditor": st.session_state.auditor,
                "decision": st.session_state.decision,
            }
        )

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Decision Controller — full-width prominent output
st.markdown(
    render_section_header(
        "03",
        "Decision Controller",
        "Synthesized governance verdict from neuro-symbolic agent outputs.",
    ),
    unsafe_allow_html=True,
)
decision = st.session_state.decision
if decision:
    _render_html(render_decision_html(decision))
    with st.expander("Governance Decision Context", expanded=True):
        decision_context = _normalize_decision_context(decision)
        context_payload = {
            "procurement_route": decision_context.get("procurement_route"),
            "route_is_legal": decision_context.get("route_is_legal"),
            "is_exception_route": decision_context.get("is_exception_route") or decision_context.get("exception_route"),
            "authority_required": decision_context.get("authority_required") or decision_context.get("requires_authority_validation"),
            "authority_verified": decision_context.get("authority_verified"),
            "conditional_approval_required": decision_context.get("conditional_approval_required"),
            "policy_statuses": decision_context.get("policy_statuses"),
            "evidence_sufficient": decision_context.get("evidence_sufficient"),
        }
        st.json(context_payload)
    with st.expander("Decision logic trace", expanded=False):
        st.markdown(
            """
            | Priority | Condition | Outcome |
            |----------|-----------|---------|
            | 1 | Any **hard** rule fails (e.g. blocked vendor, budget breach) | **REJECT** |
            | 2 | Missing authority, ambiguous evidence, or policy review signals | **ESCALATE** |
            | 3 | Controls pass and route/evidence are valid | **PROCEED / CONDITIONALLY_ALLOWED** |
            """
        )
        st.json(
            {
                "decision": decision.get("decision"),
                "risk_level": decision.get("risk_level"),
                "hard_failures": decision.get("hard_failures"),
                "soft_failures": decision.get("soft_failures"),
            }
        )
else:
    st.markdown(
        """
        <div class="decision-hero escalate" style="opacity:0.55;">
            <div class="decision-hero-inner">
                <div class="decision-hero-top">
                    <span class="decision-hero-label">Final Decision</span>
                    <span class="decision-risk risk-medium">— RISK</span>
                </div>
                <div class="decision-hero-verdict">
                    <span class="decision-hero-icon">◈</span>
                    <span class="decision-hero-text" style="font-size:1.4rem;color:#64748b;">AWAITING</span>
                </div>
                <p class="decision-hero-explanation" style="color:#64748b;">
                    Run the governance pipeline to synthesize APPROVE, ESCALATE, or REJECT.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown('<hr class="divider">', unsafe_allow_html=True)

st.markdown(
    render_section_header(
        "03B",
        "Governance Intelligence Dashboard",
        "Symbolic policy assessment, governance risk, and recommendation context.",
    ),
    unsafe_allow_html=True,
)
if g.get("output"):
    _render_html(render_governance_dashboard_html(g["output"]))
    with st.expander("Governance intelligence trace", expanded=False):
        st.json(
            {
                "governance_severity": g["output"].get("governance_severity"),
                "governance_risk": g["output"].get("governance_risk"),
                "governance_score": g["output"].get("governance_score"),
                "governance_recommendation": g["output"].get("governance_recommendation"),
                "policy_violation_summary": g["output"].get("policy_violation_summary", []),
            }
        )
else:
    st.info("Run the governance pipeline to generate governance intelligence analytics.")

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Governance audit trail (Auditor Agent)
st.markdown(
    render_section_header(
        "04",
        "Auditability",
        "Decision trace, policy evidence, and audit integrity for governance review.",
    ),
    unsafe_allow_html=True,
)
auditor_out = st.session_state.auditor.get("output") if st.session_state.auditor else None
if auditor_out:
    _render_html(render_audit_trail_html(auditor_out))
    col_dl1, col_dl2, _ = st.columns([1, 1, 3])
    with col_dl1:
        st.download_button(
            "Export audit trail (JSON)",
            data=json.dumps(auditor_out, indent=2),
            file_name=f"governance_audit_{auditor_out.get('audit_id', 'export')}.json",
            mime="application/json",
            use_container_width=True,
        )
    with col_dl2:
        st.caption(f"Sealed {auditor_out.get('completed_at', '')}")
        if auditor_out.get("persistent_record_hash"):
            st.caption(f"Record hash: {auditor_out.get('persistent_record_hash')[:24]}…")
else:
    _render_html(render_audit_trail_html({}), fallback='<div class="audit-trail-summary"><p style="color:#64748b;font-size:0.85rem;">Audit trail unavailable.</p></div>')

st.markdown(
    render_section_header(
        "05",
        "Persistent Audit Registry",
        "Historical governance records and integrity evidence retained in the local audit store.",
    ),
    unsafe_allow_html=True,
)

store = get_audit_store()
records = store.read_all(limit=200)
if records:
    st.caption(f"Append-only store: `{store.path}` · {len(records)} records")
    viewer_rows = []
    for r in records:
        viewer_rows.append(
            {
                "timestamp": r.get("timestamp"),
                "audit_id": r.get("audit_id"),
                "decision": r.get("final_decision"),
                "risk_level": r.get("risk_level"),
                "trace_id": r.get("trace_id"),
                "record_hash": str(r.get("record_hash", ""))[:22] + "…",
                "prev_hash": str(r.get("prev_hash", ""))[:22] + "…",
            }
        )
    st.dataframe(viewer_rows, use_container_width=True, hide_index=True)
    with st.expander("Persistent audit records (raw JSON)", expanded=False):
        st.json(records)
    st.download_button(
        "Export persistent audit log (JSON)",
        data=json.dumps(records, indent=2),
        file_name="persistent_audit_registry.json",
        mime="application/json",
        use_container_width=False,
    )
else:
    st.info("No persistent audit records yet. Run the governance pipeline to create the first record.")

# Footer
st.markdown(
    render_section_header(
        "06",
        "Agent Communication Timeline",
        "Sequential inter-agent communication for proposal, governance validation, and audit confirmation.",
    ),
    unsafe_allow_html=True,
)
_render_html(_timeline_html(st.session_state.audit_log), fallback='<div class="timeline-panel"><p style="color:#64748b;font-size:0.8rem;">No agent communication yet.</p></div>')

st.markdown(
    render_section_header(
        "07",
        "Research Evaluation",
        "Frozen benchmark — 30 test scenarios.",
    ),
    unsafe_allow_html=True,
)

st.caption("Verified benchmark values from the repository's frozen evaluation outputs.")
_render_html(_render_research_benchmark_table(), fallback='<div class="benchmark-panel"><p style="color:#64748b;font-size:0.85rem;">Benchmark table unavailable.</p></div>')
st.info("The Neuro-Symbolic system achieves perfect policy identification metrics on the frozen benchmark, while remaining errors are concentrated in route selection and final decision synthesis.")

st.markdown(
    render_section_header(
        "08",
        "Error Analysis",
        "Documented limitation families in the current prototype.",
    ),
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div style="display:grid; gap:1rem; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));">
        <div style="padding:1rem 1.1rem; border:1px solid rgba(148,163,184,0.2); border-radius:12px; background:rgba(15,23,42,0.65);">
            <div style="font-family:IBM Plex Mono, monospace; font-size:0.72rem; letter-spacing:0.08em; text-transform:uppercase; color:#fbbf24; margin-bottom:0.5rem;">Failure family 1</div>
            <div style="font-size:1.05rem; font-weight:600; color:#f8fafc; margin-bottom:0.4rem;">Purchase committee route resolution</div>
            <div style="color:#cbd5e1; line-height:1.5;">The system may select a direct purchase route when the benchmark expectation is purchase committee routing.</div>
        </div>
        <div style="padding:1rem 1.1rem; border:1px solid rgba(148,163,184,0.2); border-radius:12px; background:rgba(15,23,42,0.65);">
            <div style="font-family:IBM Plex Mono, monospace; font-size:0.72rem; letter-spacing:0.08em; text-transform:uppercase; color:#fbbf24; margin-bottom:0.5rem;">Failure family 2</div>
            <div style="font-size:1.05rem; font-weight:600; color:#f8fafc; margin-bottom:0.4rem;">Limited tender final decision synthesis</div>
            <div style="color:#cbd5e1; line-height:1.5;">The route may be correctly identified while the final decision differs from the frozen gold expectation. The current implementation documents this as a remaining decision-stage limitation.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container():
    if st.button("Run Evaluation Suite", use_container_width=False):
        st.session_state["eval_results"] = evaluate_performance()

    eval_results = st.session_state.get("eval_results")
    if eval_results:
        summary = eval_results["summary"]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Extraction Accuracy", f"{summary['extraction_accuracy']:.1f}%")
        k2.metric("Rule Validation Accuracy", f"{summary['rule_validation_accuracy']:.1f}%")
        k3.metric("Decision Consistency", f"{summary['decision_consistency']:.1f}%")
        k4.metric("Average Processing Time", f"{summary['avg_processing_time_ms']:.2f} ms")

        s1, s2, s3 = st.columns(3)
        s1.markdown(
            f"""
            <div class="metric-pill"><span>Total scenarios tested</span>
            <span>{summary['total_scenarios']}</span></div>
            """,
            unsafe_allow_html=True,
        )
        s2.markdown(
            f"""
            <div class="metric-pill"><span>Successful validations</span>
            <span>{summary['successful_validations']}</span></div>
            """,
            unsafe_allow_html=True,
        )
        s3.markdown(
            f"""
            <div class="metric-pill"><span>Failed cases</span>
            <span>{summary['failed_cases']}</span></div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            metric_df = pd.DataFrame(eval_results["metric_rows"])
            st.caption("Quality metrics (%)")
            st.bar_chart(metric_df.set_index("metric"))
        with c2:
            timing_df = pd.DataFrame(eval_results["scenario_rows"])[["scenario", "processing_ms"]]
            st.caption("Processing time per scenario (ms)")
            st.bar_chart(timing_df.set_index("scenario"))

        st.caption("Scenario-level evaluation")
        st.dataframe(pd.DataFrame(eval_results["scenario_rows"]), use_container_width=True, hide_index=True)
    else:
        st.info("The benchmark remains frozen and reproducible; this section is included for research inspection and interpretation, not for benchmark modification.")

# Footer
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.caption(
    "HNS-MAG Demo · Hybrid Neuro-Symbolic Multi-Agent Framework for "
    "Auditable Autonomous Governance · University Project"
)
