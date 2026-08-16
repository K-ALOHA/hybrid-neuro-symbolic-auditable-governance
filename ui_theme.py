"""
Enterprise UI theme — dark console styling, badges, governance score, progress.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Theme CSS
# ---------------------------------------------------------------------------
THEME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --bg-deep: #06080f;
    --bg-panel: #0c1019;
    --bg-card: #121826;
    --bg-elevated: #181f2e;
    --border: rgba(99, 102, 241, 0.14);
    --border-bright: rgba(129, 140, 248, 0.28);
    --accent-cyan: #38bdf8;
    --accent-indigo: #818cf8;
    --accent-violet: #a78bfa;
    --accent-emerald: #34d399;
    --accent-amber: #fbbf24;
    --accent-rose: #f87171;
    --text-primary: #f8fafc;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --text-dim: #64748b;
    --font-sans: 'DM Sans', system-ui, -apple-system, sans-serif;
    --font-mono: 'IBM Plex Mono', 'JetBrains Mono', monospace;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --shadow-panel: 0 4px 24px rgba(0, 0, 0, 0.45);
    --glow-cyan: 0 0 32px rgba(56, 189, 248, 0.18);
    --glow-indigo: 0 0 32px rgba(129, 140, 248, 0.2);
    --glow-emerald: 0 0 32px rgba(52, 211, 153, 0.18);
}

.stApp {
    background:
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(99, 102, 241, 0.12), transparent),
        radial-gradient(ellipse 60% 40% at 100% 50%, rgba(56, 189, 248, 0.06), transparent),
        linear-gradient(180deg, #06080f 0%, #0a0f18 40%, #080c14 100%);
    font-family: var(--font-sans);
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
}

.block-container {
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
    max-width: 1440px;
}

#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Typography */
.hero-eyebrow {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--accent-indigo);
    margin: 0 0 0.35rem;
}
.hero-title {
    font-family: var(--font-sans);
    font-size: clamp(1.65rem, 3.2vw, 2.35rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.15;
    background: linear-gradient(105deg, #e0e7ff 0%, #38bdf8 45%, #a78bfa 85%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.4rem;
}
.hero-lead {
    font-size: 1rem;
    font-weight: 400;
    color: var(--text-secondary);
    line-height: 1.55;
    max-width: 52rem;
    margin: 0;
}

/* Status badges */
.badge-row {
    display: flex;
    gap: 0.45rem;
    flex-wrap: wrap;
    margin-top: 1rem;
}
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-family: var(--font-mono);
    font-size: 0.62rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 0.3rem 0.65rem;
    border-radius: 999px;
    border: 1px solid transparent;
    white-space: nowrap;
}
.status-badge .badge-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
}
.status-badge.badge-neutral {
    color: var(--text-muted);
    background: rgba(148, 163, 184, 0.08);
    border-color: rgba(148, 163, 184, 0.2);
}
.status-badge.badge-neutral .badge-dot { background: #94a3b8; }
.status-badge.badge-live {
    color: var(--accent-emerald);
    background: rgba(52, 211, 153, 0.1);
    border-color: rgba(52, 211, 153, 0.35);
}
.status-badge.badge-live .badge-dot {
    background: var(--accent-emerald);
    box-shadow: 0 0 8px var(--accent-emerald);
    animation: pulse-dot 1.5s ease-in-out infinite;
}
.status-badge.badge-info {
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.1);
    border-color: rgba(56, 189, 248, 0.3);
}
.status-badge.badge-info .badge-dot { background: var(--accent-cyan); }
.status-badge.badge-warn {
    color: var(--accent-amber);
    background: rgba(251, 191, 36, 0.1);
    border-color: rgba(251, 191, 36, 0.35);
}
.status-badge.badge-warn .badge-dot { background: var(--accent-amber); }
.status-badge.badge-danger {
    color: var(--accent-rose);
    background: rgba(248, 113, 113, 0.1);
    border-color: rgba(248, 113, 113, 0.35);
}
.status-badge.badge-danger .badge-dot { background: var(--accent-rose); }
.status-badge.badge-accent {
    color: #c4b5fd;
    background: rgba(129, 140, 248, 0.12);
    border-color: rgba(167, 139, 250, 0.35);
}
.status-badge.badge-accent .badge-dot { background: var(--accent-violet); }

@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.8); }
}

/* Governance score */
.governance-score-card {
    background: linear-gradient(145deg, rgba(18, 24, 38, 0.98), rgba(12, 16, 25, 0.95));
    border: 1px solid var(--border-bright);
    border-radius: var(--radius-lg);
    padding: 1.15rem 1.25rem;
    box-shadow: var(--shadow-panel), var(--glow-indigo);
    text-align: center;
}
.governance-score-label {
    font-family: var(--font-mono);
    font-size: 0.6rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--text-dim);
    margin-bottom: 0.65rem;
}
.governance-score-ring {
    position: relative;
    width: 108px;
    height: 108px;
    margin: 0 auto 0.65rem;
}
.governance-score-ring svg {
    width: 100%;
    height: 100%;
    transform: rotate(-90deg);
}
.governance-score-ring .ring-bg {
    fill: none;
    stroke: rgba(148, 163, 184, 0.12);
    stroke-width: 8;
}
.governance-score-ring .ring-fill {
    fill: none;
    stroke-width: 8;
    stroke-linecap: round;
    transition: stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    animation: ring-glow 2.5s ease-in-out infinite;
}
.governance-score-ring.score-excellent .ring-fill { stroke: url(#scoreGradGreen); }
.governance-score-ring.score-good .ring-fill { stroke: url(#scoreGradCyan); }
.governance-score-ring.score-fair .ring-fill { stroke: url(#scoreGradAmber); }
.governance-score-ring.score-poor .ring-fill { stroke: url(#scoreGradRose); }
.governance-score-ring.score-idle .ring-fill { stroke: rgba(100, 116, 139, 0.4); }
@keyframes ring-glow {
    0%, 100% { filter: drop-shadow(0 0 4px rgba(129, 140, 248, 0.3)); }
    50% { filter: drop-shadow(0 0 12px rgba(56, 189, 248, 0.45)); }
}
.governance-score-value {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.governance-score-value .score-num {
    font-family: var(--font-sans);
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    line-height: 1;
}
.governance-score-value .score-unit {
    font-family: var(--font-mono);
    font-size: 0.55rem;
    color: var(--text-dim);
    letter-spacing: 0.08em;
    margin-top: 0.15rem;
}
.governance-score-tier {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.governance-score-tier.tier-excellent { color: var(--accent-emerald); }
.governance-score-tier.tier-good { color: var(--accent-cyan); }
.governance-score-tier.tier-fair { color: var(--accent-amber); }
.governance-score-tier.tier-poor { color: var(--accent-rose); }
.governance-score-tier.tier-idle { color: var(--text-dim); }
.governance-score-breakdown {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.35rem;
    margin-top: 0.75rem;
    padding-top: 0.75rem;
    border-top: 1px solid rgba(148, 163, 184, 0.1);
}
.governance-score-breakdown span {
    font-size: 0.62rem;
    color: var(--text-dim);
    text-align: left;
}
.governance-score-breakdown strong {
    display: block;
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: var(--text-secondary);
    font-weight: 600;
    margin-top: 0.1rem;
}

/* Session panel */
.session-panel {
    text-align: right;
    padding-top: 0.5rem;
}
.session-panel .session-label {
    font-family: var(--font-mono);
    font-size: 0.62rem;
    letter-spacing: 0.12em;
    color: var(--text-dim);
    text-transform: uppercase;
}
.session-panel .session-clock {
    font-family: var(--font-mono);
    font-size: 1.35rem;
    font-weight: 600;
    color: var(--accent-cyan);
    letter-spacing: 0.02em;
    margin: 0.15rem 0;
}
.session-panel .session-meta {
    font-size: 0.78rem;
    color: var(--text-muted);
}

/* Section separators */
.section-separator {
    margin: 2rem 0 1.35rem;
}
.section-separator .section-line {
    height: 1px;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(129, 140, 248, 0.35) 20%,
        rgba(56, 189, 248, 0.25) 50%,
        rgba(129, 140, 248, 0.35) 80%,
        transparent
    );
    margin-bottom: 1rem;
}
.section-header {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
}
.section-index {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    font-weight: 600;
    color: var(--accent-indigo);
    background: rgba(99, 102, 241, 0.15);
    border: 1px solid rgba(129, 140, 248, 0.3);
    border-radius: var(--radius-sm);
    padding: 0.35rem 0.5rem;
    min-width: 2rem;
    text-align: center;
    letter-spacing: 0.05em;
}
.section-titles h2 {
    font-family: var(--font-sans);
    font-size: 1.15rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--text-primary);
    margin: 0 0 0.2rem;
}
.section-titles p {
    font-size: 0.82rem;
    color: var(--text-muted);
    margin: 0;
    line-height: 1.4;
}
hr.divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--border-bright), transparent);
    margin: 1.75rem 0;
}

/* Pipeline progress tracker */
.pipeline-tracker {
    background: rgba(12, 16, 25, 0.85);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 1rem 1.15rem 1.1rem;
    margin: 1rem 0 0.5rem;
}
.pipeline-tracker-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.85rem;
}
.pipeline-tracker-title {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
}
.pipeline-tracker-pct {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--accent-cyan);
}
.pipeline-bar-outer {
    height: 6px;
    background: rgba(148, 163, 184, 0.1);
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 1rem;
}
.pipeline-bar-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #6366f1, #38bdf8, #34d399);
    background-size: 200% 100%;
    transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}
.pipeline-bar-fill.animated {
    animation: shimmer-bar 2s linear infinite;
}
@keyframes shimmer-bar {
    0% { background-position: 100% 0; }
    100% { background-position: -100% 0; }
}
.pipeline-bar-fill::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        transparent,
        rgba(255, 255, 255, 0.25),
        transparent
    );
    animation: sweep 1.8s ease-in-out infinite;
}
@keyframes sweep {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}
.pipeline-stages {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.5rem;
}
@media (max-width: 768px) {
    .pipeline-stages { grid-template-columns: repeat(2, 1fr); }
}
.pipeline-stage {
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
    padding: 0.5rem 0.55rem;
    border-radius: var(--radius-sm);
    border: 1px solid transparent;
    transition: background 0.25s, border-color 0.25s;
}
.pipeline-stage.pending { opacity: 0.45; }
.pipeline-stage.active {
    background: rgba(56, 189, 248, 0.08);
    border-color: rgba(56, 189, 248, 0.25);
}
.pipeline-stage.complete {
    background: rgba(52, 211, 153, 0.06);
    border-color: rgba(52, 211, 153, 0.2);
}
.pipeline-stage.blocked {
    background: rgba(248, 113, 113, 0.08);
    border-color: rgba(248, 113, 113, 0.25);
}
.stage-indicator {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.65rem;
    font-weight: 700;
    flex-shrink: 0;
    font-family: var(--font-mono);
    border: 2px solid rgba(148, 163, 184, 0.25);
    color: var(--text-dim);
    background: rgba(15, 23, 42, 0.8);
}
.pipeline-stage.active .stage-indicator {
    border-color: var(--accent-cyan);
    color: var(--accent-cyan);
    animation: stage-pulse 1.2s ease-in-out infinite;
}
.pipeline-stage.complete .stage-indicator {
    border-color: var(--accent-emerald);
    background: rgba(52, 211, 153, 0.2);
    color: var(--accent-emerald);
}
.pipeline-stage.blocked .stage-indicator {
    border-color: var(--accent-rose);
    color: var(--accent-rose);
}
@keyframes stage-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.4); }
    50% { box-shadow: 0 0 0 6px rgba(56, 189, 248, 0); }
}
.stage-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-secondary);
    line-height: 1.25;
}
.stage-sublabel {
    font-size: 0.62rem;
    color: var(--text-dim);
    margin-top: 0.1rem;
}

/* Agent cards */
.agent-card {
    background: linear-gradient(160deg, rgba(24, 31, 46, 0.95), rgba(12, 16, 25, 0.92));
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.25rem 1.35rem;
    min-height: 220px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, box-shadow 0.3s, transform 0.25s;
}
.agent-card:hover {
    transform: translateY(-2px);
    border-color: var(--border-bright);
}
.agent-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}
.agent-card.neural::before { background: linear-gradient(90deg, #38bdf8, #0ea5e9); }
.agent-card.governor::before { background: linear-gradient(90deg, #a78bfa, #818cf8); }
.agent-card.auditor::before { background: linear-gradient(90deg, #34d399, #10b981); }
.agent-card.neural { box-shadow: var(--glow-cyan); }
.agent-card.governor { box-shadow: var(--glow-indigo); }
.agent-card.auditor { box-shadow: var(--glow-emerald); }
.agent-icon { font-size: 1.75rem; margin-bottom: 0.5rem; }
.agent-name {
    font-weight: 600;
    font-size: 1.05rem;
    letter-spacing: -0.01em;
    margin-bottom: 0.15rem;
}
.agent-role {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.75rem;
}
.agent-status {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 600;
    padding: 0.22rem 0.6rem;
    border-radius: 6px;
    margin-bottom: 0.65rem;
    letter-spacing: 0.04em;
}
.agent-status.idle { background: rgba(148, 163, 184, 0.1); color: #94a3b8; }
.agent-status.running { background: rgba(251, 191, 36, 0.12); color: #fbbf24; }
.agent-status.done { background: rgba(52, 211, 153, 0.12); color: #34d399; }
.agent-status.blocked { background: rgba(248, 113, 113, 0.12); color: #f87171; }
.pulse {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: currentColor;
    animation: pulse 1.2s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.35; transform: scale(0.85); }
}
.metric-pill {
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    padding: 0.38rem 0;
    border-bottom: 1px solid rgba(148, 163, 184, 0.08);
}
.metric-pill span:last-child {
    font-family: var(--font-mono);
    color: var(--accent-cyan);
    font-weight: 500;
}

/* Decision hero (preserved from app) */
.decision-hero {
    position: relative;
    border-radius: 18px;
    overflow: hidden;
    margin: 0.5rem 0 1.25rem;
    border: 1px solid rgba(167, 139, 250, 0.35);
}
.decision-hero-glow {
    position: absolute;
    inset: 0;
    opacity: 0.45;
    pointer-events: none;
}
.decision-hero.approve .decision-hero-glow {
    background: radial-gradient(ellipse at top, rgba(52, 211, 153, 0.35), transparent 65%);
}
.decision-hero.escalate .decision-hero-glow {
    background: radial-gradient(ellipse at top, rgba(251, 191, 36, 0.35), transparent 65%);
}
.decision-hero.reject .decision-hero-glow {
    background: radial-gradient(ellipse at top, rgba(251, 113, 133, 0.4), transparent 65%);
}
.decision-hero-inner {
    position: relative;
    padding: 1.75rem 2rem;
    background: linear-gradient(135deg, rgba(18, 24, 38, 0.97), rgba(30, 27, 75, 0.45));
}
.decision-hero.approve { box-shadow: 0 0 48px rgba(52, 211, 153, 0.22); border-color: rgba(52, 211, 153, 0.45); }
.decision-hero.escalate { box-shadow: 0 0 48px rgba(251, 191, 36, 0.2); border-color: rgba(251, 191, 36, 0.45); }
.decision-hero.reject { box-shadow: 0 0 48px rgba(251, 113, 133, 0.25); border-color: rgba(251, 113, 133, 0.5); }
.decision-hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
}
.decision-hero-label {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: #c4b5fd;
    font-weight: 600;
}
.decision-risk {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    letter-spacing: 0.08em;
}
.decision-risk.risk-low { color: #34d399; background: rgba(52, 211, 153, 0.15); border: 1px solid rgba(52, 211, 153, 0.4); }
.decision-risk.risk-medium { color: #fbbf24; background: rgba(251, 191, 36, 0.12); border: 1px solid rgba(251, 191, 36, 0.4); }
.decision-risk.risk-high { color: #fb923c; background: rgba(251, 146, 60, 0.12); border: 1px solid rgba(251, 146, 60, 0.4); }
.decision-risk.risk-critical { color: #fb7185; background: rgba(251, 113, 133, 0.15); border: 1px solid rgba(251, 113, 133, 0.45); animation: fail-pulse 2s ease-in-out infinite; }
.decision-hero-verdict {
    display: flex;
    align-items: center;
    gap: 0.85rem;
    margin-bottom: 0.85rem;
}
.decision-hero-icon {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.6rem;
    font-weight: 700;
}
.decision-hero.approve .decision-hero-icon { background: rgba(52, 211, 153, 0.2); color: #34d399; }
.decision-hero.escalate .decision-hero-icon { background: rgba(251, 191, 36, 0.2); color: #fbbf24; }
.decision-hero.reject .decision-hero-icon { background: rgba(251, 113, 133, 0.2); color: #fb7185; }
.decision-hero-text {
    font-size: 2.4rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1;
}
.decision-hero.approve .decision-hero-text { color: #34d399; }
.decision-hero.escalate .decision-hero-text { color: #fbbf24; }
.decision-hero.reject .decision-hero-text { color: #fb7185; }
.decision-hero-explanation {
    font-size: 0.95rem;
    line-height: 1.55;
    color: #cbd5e1;
    margin: 0 0 1rem;
    max-width: 900px;
}
.decision-trigger-row { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 1rem; }
.decision-trigger {
    font-family: var(--font-mono);
    font-size: 0.62rem;
    padding: 0.2rem 0.5rem;
    border-radius: 6px;
}
.decision-trigger.hard { color: #fb7185; background: rgba(251, 113, 133, 0.12); }
.decision-trigger.soft { color: #fbbf24; background: rgba(251, 191, 36, 0.12); }
.decision-hero-meta {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.65rem;
    padding-top: 0.85rem;
    border-top: 1px solid rgba(148, 163, 184, 0.15);
}
.decision-meta-item span {
    display: block;
    font-size: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748b;
    margin-bottom: 0.2rem;
}
.decision-meta-item strong {
    font-family: var(--font-mono);
    font-size: 0.78rem;
    color: #e2e8f0;
    font-weight: 600;
}
@media (max-width: 768px) {
    .decision-hero-meta { grid-template-columns: repeat(2, 1fr); }
    .decision-hero-text { font-size: 1.75rem; }
}

/* Neural / Governor / Audit panels */
.extraction-panel {
    margin-top: 1rem;
    padding: 1rem 1.1rem;
    border-radius: var(--radius-md);
    background: rgba(8, 47, 73, 0.35);
    border: 1px solid rgba(56, 189, 248, 0.22);
}
.extraction-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.85rem;
}
.extraction-title {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--accent-cyan);
    font-weight: 600;
}
.extraction-confidence {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: var(--accent-emerald);
    padding: 0.15rem 0.5rem;
    border-radius: 6px;
    background: rgba(52, 211, 153, 0.12);
}
.extraction-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.65rem;
}
.extraction-tile {
    background: rgba(6, 8, 15, 0.55);
    border-radius: 10px;
    padding: 0.65rem 0.75rem;
    border: 1px solid rgba(56, 189, 248, 0.1);
}
.extraction-tile.amount { border-color: rgba(56, 189, 248, 0.25); }
.extraction-tile.department { border-color: rgba(167, 139, 250, 0.25); }
.extraction-tile.vendor { border-color: rgba(52, 211, 153, 0.25); }
.extraction-tile.unknown .extraction-value { color: #64748b; }
.extraction-label {
    display: block;
    font-size: 0.62rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-bottom: 0.35rem;
}
.extraction-value {
    display: block;
    font-family: var(--font-mono);
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.3;
    word-break: break-word;
}
.extraction-tile.amount .extraction-value { color: #38bdf8; }
.extraction-tile.department .extraction-value { color: #c4b5fd; }
.extraction-tile.vendor .extraction-value { color: #6ee7b7; }

.governor-rules-panel {
    margin-top: 1rem;
    padding: 1rem 1.1rem;
    border-radius: var(--radius-md);
    background: rgba(46, 16, 101, 0.28);
    border: 1px solid rgba(167, 139, 250, 0.25);
}
.governor-rules-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-bottom: 0.35rem;
}
.governor-rules-title {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #c4b5fd;
    font-weight: 600;
}
.governor-policy-banner {
    font-family: var(--font-mono);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
}
.governor-policy-banner.pass {
    color: #34d399;
    background: rgba(52, 211, 153, 0.15);
    border: 1px solid rgba(52, 211, 153, 0.35);
}
.governor-policy-banner.fail {
    color: #fb7185;
    background: rgba(251, 113, 133, 0.12);
    border: 1px solid rgba(251, 113, 133, 0.35);
}
.governor-rules-score {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: #94a3b8;
    margin-bottom: 0.65rem;
}
.rule-cards-stack { display: flex; flex-direction: column; gap: 0.5rem; }
.rule-card {
    border-radius: 10px;
    padding: 0.65rem 0.75rem;
    border: 1px solid transparent;
    background: rgba(6, 8, 15, 0.55);
}
.rule-card.pass { border-color: rgba(52, 211, 153, 0.3); box-shadow: inset 3px 0 0 #34d399; }
.rule-card.fail { border-color: rgba(251, 113, 133, 0.35); box-shadow: inset 3px 0 0 #fb7185; }
.rule-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.35rem;
}
.rule-name { font-size: 0.78rem; font-weight: 600; color: #e2e8f0; }
.rule-status {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-family: var(--font-mono);
    font-size: 0.65rem;
    font-weight: 700;
    padding: 0.15rem 0.45rem;
    border-radius: 6px;
}
.rule-status.pass { color: #34d399; background: rgba(52, 211, 153, 0.15); }
.rule-status.fail {
    color: #fb7185;
    background: rgba(251, 113, 133, 0.15);
    animation: fail-pulse 2s ease-in-out infinite;
}
@keyframes fail-pulse {
    0%, 100% { box-shadow: 0 0 0 rgba(251, 113, 133, 0); }
    50% { box-shadow: 0 0 10px rgba(251, 113, 133, 0.35); }
}
.rule-icon {
    display: inline-flex;
    width: 14px;
    height: 14px;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    font-size: 0.55rem;
}
.rule-status.pass .rule-icon { background: rgba(52, 211, 153, 0.35); }
.rule-status.fail .rule-icon { background: rgba(251, 113, 133, 0.35); }
.rule-reason { margin: 0; font-size: 0.72rem; line-height: 1.45; color: #94a3b8; }
.rule-severity {
    font-family: var(--font-mono);
    font-size: 0.55rem;
    font-weight: 700;
    margin-left: 0.35rem;
    padding: 0.1rem 0.35rem;
    border-radius: 4px;
}
.rule-severity.hard { color: #fb7185; background: rgba(251, 113, 133, 0.15); }
.rule-severity.soft { color: #fbbf24; background: rgba(251, 191, 36, 0.15); }
.vendor-risk-chip {
    font-family: var(--font-mono);
    font-size: 0.58rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    border-radius: 999px;
    padding: 0.18rem 0.5rem;
    margin-left: 0.35rem;
}
.vendor-risk-chip.low { color: #34d399; background: rgba(52, 211, 153, 0.18); }
.vendor-risk-chip.medium { color: #fbbf24; background: rgba(251, 191, 36, 0.18); }
.vendor-risk-chip.high { color: #fb7185; background: rgba(251, 113, 133, 0.18); }

.vendor-governance-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    align-items: center;
    margin: 0.5rem 0 0.75rem;
    padding: 0.55rem 0.6rem;
    border-radius: 10px;
    background: rgba(6, 8, 15, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.15);
}
.vendor-governance-status {
    font-family: var(--font-mono);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    border-radius: 999px;
    padding: 0.22rem 0.55rem;
}
.vendor-governance-status.pass,
.vendor-governance-status.approved { color: #34d399; background: rgba(52, 211, 153, 0.18); }
.vendor-governance-status.escalate,
.vendor-governance-status.unknown { color: #fbbf24; background: rgba(251, 191, 36, 0.18); }
.vendor-governance-status.reject,
.vendor-governance-status.blocked { color: #fb7185; background: rgba(251, 113, 133, 0.18); }
.vendor-governance-reason {
    font-size: 0.68rem;
    color: var(--text-muted);
}

/* Agent communication timeline */
.timeline-panel {
    background: linear-gradient(180deg, rgba(6, 8, 15, 0.98), rgba(12, 16, 25, 0.95));
    border: 1px solid rgba(129, 140, 248, 0.22);
    border-radius: 14px;
    padding: 0.9rem 1rem;
}
.timeline-item {
    position: relative;
    padding: 0.7rem 0.8rem 0.75rem 0.95rem;
    margin-bottom: 0.55rem;
    border-radius: 10px;
    border: 1px solid rgba(148, 163, 184, 0.2);
    background: rgba(15, 23, 42, 0.42);
}
.timeline-item:last-child { margin-bottom: 0; }
.timeline-item::before {
    content: "";
    position: absolute;
    left: -0.55rem;
    top: 50%;
    transform: translateY(-50%);
    width: 8px;
    height: 8px;
    border-radius: 50%;
}
.timeline-item.proposer::before { background: #38bdf8; box-shadow: 0 0 10px rgba(56, 189, 248, 0.7); }
.timeline-item.governor::before { background: #a78bfa; box-shadow: 0 0 10px rgba(167, 139, 250, 0.7); }
.timeline-item.auditor::before { background: #34d399; box-shadow: 0 0 10px rgba(52, 211, 153, 0.7); }
.timeline-item.system::before { background: #94a3b8; }
.timeline-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.6rem;
    margin-bottom: 0.2rem;
}
.timeline-agent {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-primary);
}
.timeline-ts {
    font-family: var(--font-mono);
    font-size: 0.64rem;
    color: var(--text-dim);
}
.timeline-action {
    font-size: 0.7rem;
    color: #cbd5e1;
    line-height: 1.35;
}
.timeline-msg {
    margin-top: 0.3rem;
    font-size: 0.68rem;
    color: #94a3b8;
}

/* Architecture visualization */
.arch-panel {
    background: linear-gradient(180deg, rgba(6, 8, 15, 0.98), rgba(12, 16, 25, 0.95));
    border: 1px solid rgba(129, 140, 248, 0.26);
    border-radius: 14px;
    padding: 1rem;
}
.arch-flow {
    display: grid;
    grid-template-columns: 1fr;
    gap: 0.55rem;
    max-width: 900px;
    margin: 0 auto;
}
.arch-card {
    background: linear-gradient(145deg, rgba(18, 24, 38, 0.96), rgba(15, 23, 42, 0.9));
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 12px;
    padding: 0.78rem 0.9rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
}
.arch-card-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.22rem;
}
.arch-card-title {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--text-primary);
}
.arch-card-tag {
    font-family: var(--font-mono);
    font-size: 0.6rem;
    color: #93c5fd;
    background: rgba(59, 130, 246, 0.14);
    border: 1px solid rgba(96, 165, 250, 0.28);
    border-radius: 999px;
    padding: 0.14rem 0.42rem;
}
.arch-card-desc {
    font-size: 0.72rem;
    color: var(--text-muted);
    line-height: 1.4;
}
.arch-arrow {
    text-align: center;
    font-size: 1.05rem;
    color: #7dd3fc;
    line-height: 1;
    text-shadow: 0 0 16px rgba(56, 189, 248, 0.42);
}

.audit-trail-panel {
    border-radius: var(--radius-lg);
    border: 1px solid rgba(52, 211, 153, 0.22);
    background: linear-gradient(180deg, rgba(6, 8, 15, 0.98), rgba(12, 16, 25, 0.95));
    overflow: hidden;
    box-shadow: 0 0 32px rgba(52, 211, 153, 0.08);
}
.audit-trail-panel.empty { opacity: 0.7; padding: 1.25rem; }
.audit-trail-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.85rem 1.1rem;
    border-bottom: 1px solid rgba(52, 211, 153, 0.15);
    background: rgba(6, 78, 59, 0.15);
}
.audit-trail-title {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #34d399;
}
.audit-trail-meta {
    font-family: var(--font-mono);
    font-size: 0.65rem;
    color: #64748b;
}
.audit-trail-empty { color: #64748b; font-size: 0.9rem; margin: 0; }
.audit-trail-summary {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    padding: 0.75rem 1rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.1);
}
.audit-summary-chip {
    background: rgba(6, 8, 15, 0.6);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 8px;
    padding: 0.35rem 0.65rem;
    min-width: 100px;
}
.audit-summary-chip .chip-label {
    display: block;
    font-size: 0.58rem;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #64748b;
}
.audit-summary-chip .chip-value {
    font-size: 0.78rem;
    font-weight: 600;
    color: #e2e8f0;
}
.audit-summary-chip .chip-value.mono {
    font-family: var(--font-mono);
    font-size: 0.68rem;
}
.audit-summary-chip.decision-approve .chip-value { color: #34d399; }
.audit-summary-chip.decision-escalate .chip-value { color: #fbbf24; }
.audit-summary-chip.decision-reject .chip-value { color: #fb7185; }
.audit-summary-chip.attestation-sealed .chip-value { color: #34d399; }
.audit-summary-chip.attestation-review .chip-value { color: #fbbf24; }
.audit-trail-console { padding: 0; }
.audit-console-bar {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.45rem 0.85rem;
    background: #0a0e14;
    border-bottom: 1px solid #1e293b;
}
.audit-console-bar .dot { width: 10px; height: 10px; border-radius: 50%; }
.audit-console-bar .dot.red { background: #ff5f57; }
.audit-console-bar .dot.yellow { background: #febc2e; }
.audit-console-bar .dot.green { background: #28c840; }
.audit-console-bar .console-title {
    margin-left: 0.5rem;
    font-family: var(--font-mono);
    font-size: 0.68rem;
    color: #8b949e;
}
.audit-trail-body {
    max-height: 380px;
    overflow-y: auto;
    padding: 0.5rem 0;
    font-family: var(--font-mono);
    font-size: 0.68rem;
    line-height: 1.55;
    background: #0a0e14;
}
.audit-line {
    display: grid;
    grid-template-columns: 36px 175px 72px 72px 1fr;
    gap: 0.5rem;
    padding: 0.28rem 0.85rem;
    border-left: 3px solid transparent;
}
.audit-line:hover { background: rgba(56, 189, 248, 0.06); }
.audit-line.status-pass { border-left-color: #34d399; }
.audit-line.status-fail { border-left-color: #fb7185; }
.audit-line.status-warn { border-left-color: #fbbf24; }
.audit-line.status-decision { border-left-color: #a78bfa; background: rgba(167, 139, 250, 0.06); }
.audit-line.status-info { border-left-color: #38bdf8; }
.audit-line.status-sys { border-left-color: #64748b; }
.audit-seq { color: #484f58; }
.audit-ts { color: #6e7681; }
.audit-phase { color: #79c0ff; font-weight: 600; }
.audit-status { font-weight: 700; }
.audit-line.status-pass .audit-status { color: #34d399; }
.audit-line.status-fail .audit-status { color: #fb7185; }
.audit-line.status-warn .audit-status { color: #fbbf24; }
.audit-line.status-decision .audit-status { color: #c4b5fd; }
.audit-line.status-info .audit-status { color: #38bdf8; }
.audit-line.status-sys .audit-status { color: #94a3b8; }
.audit-msg { color: #c9d1d9; word-break: break-word; }
@media (max-width: 900px) {
    .audit-line {
        grid-template-columns: 32px 1fr;
        grid-template-rows: auto auto;
    }
    .audit-phase, .audit-status { grid-column: 2; display: inline; margin-right: 0.5rem; }
    .audit-ts { grid-column: 2; }
    .audit-msg { grid-column: 1 / -1; padding-left: 2.5rem; }
}

/* Streamlit widgets */
.stTextArea textarea, .stTextInput input {
    background: rgba(12, 16, 25, 0.95) !important;
    border: 1px solid var(--border-bright) !important;
    color: var(--text-primary) !important;
    border-radius: var(--radius-md) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.95rem !important;
}
.stTextArea label, .stTextInput label {
    color: var(--text-muted) !important;
    font-family: var(--font-mono) !important;
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #4f46e5, #2563eb) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-md) !important;
    font-family: var(--font-sans) !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em !important;
    padding: 0.7rem 1.5rem !important;
    transition: transform 0.2s, box-shadow 0.2s !important;
    box-shadow: 0 4px 20px rgba(79, 70, 229, 0.35) !important;
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 28px rgba(56, 189, 248, 0.35) !important;
}
section[data-testid="stSidebar"] {
    background: var(--bg-panel);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: var(--font-sans);
    font-weight: 600;
    letter-spacing: -0.02em;
}
div[data-testid="stExpander"] {
    background: rgba(12, 16, 25, 0.6);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
}
div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #6366f1, #38bdf8) !important;
    border-radius: 999px;
}
div[data-testid="stProgress"] > div {
    background: rgba(148, 163, 184, 0.12) !important;
    border-radius: 999px;
}
"""



# ---------------------------------------------------------------------------
# UI component builders
# ---------------------------------------------------------------------------
_RING_R = 46
_RING_CIRC = 2 * 3.14159 * _RING_R


def status_badge(label: str, variant: str = "neutral") -> str:
    return (
        f'<span class="status-badge badge-{variant}">'
        f'<span class="badge-dot"></span>{label}</span>'
    )


def render_status_badges_row(
    *,
    pipeline_state: str,
    decision: dict[str, Any] | None,
) -> str:
    badges = [
        status_badge("Platform Online", "live"),
        status_badge("Neuro-Symbolic", "accent"),
        status_badge("SOX-Aligned", "info"),
        status_badge("Immutable Audit", "info"),
    ]
    pipeline_labels = {
        "idle": ("Pipeline Idle", "neutral"),
        "running": ("Pipeline Running", "warn"),
        "complete": ("Pipeline Complete", "live"),
    }
    plabel, pvariant = pipeline_labels.get(pipeline_state, ("Pipeline", "neutral"))
    badges.append(status_badge(plabel, pvariant))
    if decision:
        dec = decision.get("decision", "")
        dmap = {
            "APPROVE": ("Approved", "live"),
            "ESCALATE": ("Escalated", "warn"),
            "REJECT": ("Rejected", "danger"),
        }
        dlabel, dvariant = dmap.get(dec, (dec, "neutral"))
        badges.append(status_badge(dlabel, dvariant))
    return f'<div class="badge-row">{"".join(badges)}</div>'


def compute_governance_score(
    *,
    neural: dict[str, Any],
    governor: dict[str, Any],
    auditor: dict[str, Any],
    decision: dict[str, Any] | None,
    pipeline_run: bool,
) -> dict[str, Any]:
    if not pipeline_run:
        return {
            "score": None,
            "tier": "idle",
            "tier_label": "Awaiting Run",
            "breakdown": {"extraction": "—", "policy": "—", "decision": "—", "audit": "—"},
        }
    extraction_pts = 0.0
    n_out = neural.get("output")
    if n_out and neural.get("status") == "done":
        extraction_pts = float(n_out.get("confidence", 0.85)) * 100
    policy_pts = 50.0
    g_out = governor.get("output")
    if g_out:
        total = max(g_out.get("total_rules", 3), 1)
        passed = g_out.get("passed_count", 0)
        policy_pts = (passed / total) * 100
    decision_pts = 50.0
    decision_label = "—"
    if decision:
        decision_label = decision.get("decision", "—")
        decision_pts = {"APPROVE": 100.0, "ESCALATE": 55.0, "REJECT": 15.0}.get(decision_label, 50.0)
    audit_pts = 0.0
    a_out = auditor.get("output")
    if a_out and auditor.get("status") == "done":
        audit_pts = 100.0 if a_out.get("integrity_ok") else 40.0
    score = round(extraction_pts * 0.25 + policy_pts * 0.35 + decision_pts * 0.25 + audit_pts * 0.15)
    score = max(0, min(100, score))
    if score >= 85:
        tier, tier_label = "excellent", "Excellent"
    elif score >= 70:
        tier, tier_label = "good", "Strong"
    elif score >= 50:
        tier, tier_label = "fair", "Moderate"
    else:
        tier, tier_label = "poor", "At Risk"
    return {
        "score": score,
        "tier": tier,
        "tier_label": tier_label,
        "breakdown": {
            "extraction": f"{extraction_pts:.0f}%",
            "policy": f"{policy_pts:.0f}%",
            "decision": decision_label,
            "audit": f"{audit_pts:.0f}%",
        },
    }


def render_governance_score_html(score_data: dict[str, Any]) -> str:
    score = score_data.get("score")
    tier = score_data.get("tier", "idle")
    tier_label = score_data.get("tier_label", "—")
    breakdown = score_data.get("breakdown", {})
    if score is None:
        display = "—"
        offset = _RING_CIRC
        ring_class = "score-idle"
    else:
        display = str(score)
        offset = _RING_CIRC * (1 - score / 100)
        ring_class = f"score-{tier}"
    b = breakdown
    return f"""<svg width="0" height="0" style="position:absolute"><defs>
      <linearGradient id="scoreGradGreen" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#34d399"/><stop offset="100%" stop-color="#10b981"/>
      </linearGradient>
      <linearGradient id="scoreGradCyan" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#38bdf8"/><stop offset="100%" stop-color="#818cf8"/>
      </linearGradient>
      <linearGradient id="scoreGradAmber" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#fbbf24"/><stop offset="100%" stop-color="#f97316"/>
      </linearGradient>
      <linearGradient id="scoreGradRose" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#f87171"/><stop offset="100%" stop-color="#ef4444"/>
      </linearGradient>
    </defs></svg>
    <div class="governance-score-card">
      <div class="governance-score-label">Governance Health Score</div>
      <div class="governance-score-ring {ring_class}">
        <svg viewBox="0 0 108 108">
          <circle class="ring-bg" cx="54" cy="54" r="{_RING_R}"/>
          <circle class="ring-fill" cx="54" cy="54" r="{_RING_R}"
            stroke-dasharray="{_RING_CIRC:.2f}" stroke-dashoffset="{offset:.2f}"/>
        </svg>
        <div class="governance-score-value">
          <span class="score-num">{display}</span>
          <span class="score-unit">/ 100</span>
        </div>
      </div>
      <div class="governance-score-tier tier-{tier}">{tier_label}</div>
      <div class="governance-score-breakdown">
        <span>Extraction<strong>{b.get('extraction', '—')}</strong></span>
        <span>Policy<strong>{b.get('policy', '—')}</strong></span>
        <span>Decision<strong>{b.get('decision', '—')}</strong></span>
        <span>Audit<strong>{b.get('audit', '—')}</strong></span>
      </div>
    </div>"""


def render_section_header(index: str, title: str, subtitle: str = "") -> str:
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    return f"""<div class="section-separator">
      <div class="section-line"></div>
      <div class="section-header">
        <span class="section-index">{index}</span>
        <div class="section-titles"><h2>{title}</h2>{sub}</div>
      </div>
    </div>"""


def pipeline_progress_pct(neural: dict, governor: dict, auditor: dict) -> int:
    weights = {"idle": 0, "running": 1, "done": 2, "blocked": 2}
    total = sum(weights.get(ag.get("status"), 0) for ag in (neural, governor, auditor))
    if all(ag.get("status") in ("done", "blocked") for ag in (neural, governor, auditor)):
        return 100
    return min(100, int(total / 6 * 100))


def infer_pipeline_state(neural: dict, governor: dict, auditor: dict, pipeline_run: bool) -> str:
    if not pipeline_run:
        return "idle"
    if any(ag.get("status") == "running" for ag in (neural, governor, auditor)):
        return "running"
    if auditor.get("status") in ("done", "blocked"):
        return "complete"
    return "idle"


def render_pipeline_tracker(
    neural: dict[str, Any],
    governor: dict[str, Any],
    auditor: dict[str, Any],
    *,
    animate: bool = False,
) -> str:
    stages_def = [
        ("1", "Neural Agent", "Intent extraction", neural),
        ("2", "Governor Agent", "Policy validation", governor),
        ("3", "Auditor Agent", "Audit attestation", auditor),
        ("4", "Decision", "Final synthesis", None),
    ]
    active_idx = 0
    for i, (_, _, _, ag) in enumerate(stages_def[:3]):
        if ag and ag.get("status") == "running":
            active_idx = i
            break
        if ag and ag.get("status") in ("done", "blocked"):
            active_idx = i + 1
    pct = pipeline_progress_pct(neural, governor, auditor)
    anim = " animated" if animate else ""
    parts = []
    for i, (num, label, sub, ag) in enumerate(stages_def):
        if i == 3:
            dec_done = auditor.get("status") in ("done", "blocked") and governor.get("status") in ("done", "blocked")
            css = "complete" if dec_done and pct >= 75 else ("active" if pct >= 50 and auditor.get("status") == "running" else "pending")
        elif ag.get("status") == "running":
            css = "active"
        elif ag.get("status") == "done":
            css = "complete"
        elif ag.get("status") == "blocked":
            css = "blocked"
        elif i < active_idx:
            css = "complete"
        else:
            css = "pending"
        icon = "✓" if css == "complete" else ("!" if css == "blocked" else num)
        parts.append(
            f'<div class="pipeline-stage {css}"><span class="stage-indicator">{icon}</span>'
            f'<div><div class="stage-label">{label}</div>'
            f'<div class="stage-sublabel">{sub}</div></div></div>'
        )
    stages = "".join(p.replace("<div class=", "<div class=") for p in parts)
    return f"""<div class="pipeline-tracker">
      <div class="pipeline-tracker-header">
        <span class="pipeline-tracker-title">Governance Pipeline Progress</span>
        <span class="pipeline-tracker-pct">{pct}%</span>
      </div>
      <div class="pipeline-bar-outer">
        <div class="pipeline-bar-fill{anim}" style="width:{pct}%;"></div>
      </div>
      <div class="pipeline-stages">{stages}</div>
    </div>"""
