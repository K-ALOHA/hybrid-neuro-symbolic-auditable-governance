#!/usr/bin/env python3
"""
Phase 8E-B: Policy Registry Audit

Inspect policy definitions and create a semantic contract.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from policy.engine.registry_loader import load_policies


def main():
    """Audit policy registry."""
    print("Loading policy registry...")
    registry = load_policies()
    policies = registry.get("policies", [])
    
    audit = {
        "timestamp": "2026-08-18",
        "policies": {},
    }
    
    for policy in policies:
        pid = policy.get("policy_id")
        print(f"Auditing {pid}...")
        
        audit["policies"][pid] = {
            "id": pid,
            "title": policy.get("title", ""),
            "source": policy.get("source_document", ""),
            "rule": policy.get("source_rule_or_section", ""),
            "applicability": {
                "entity_types": policy.get("applicability", {}).get("entity_types", []),
                "procurement_types": policy.get("applicability", {}).get("procurement_types", []),
                "notes": policy.get("applicability", {}).get("notes", ""),
            },
            "required_facts": policy.get("required_facts", []),
            "trigger_conditions": [
                {
                    "condition_id": tc.get("condition_id", ""),
                    "expression": tc.get("expression", ""),
                    "description": tc.get("description", ""),
                }
                for tc in policy.get("trigger_conditions", [])
            ],
            "required_evidence": policy.get("required_evidence", []),
            "compliant_action": policy.get("compliant_action", ""),
            "violation_action": policy.get("violation_action", ""),
            "missing_action": policy.get("missing_information_action", ""),
            "required_authority": policy.get("required_authority", ""),
            "related_policies": policy.get("related_policies", []),
            "precedence_notes": policy.get("precedence_or_interaction_notes", ""),
            "exceptions": [
                {
                    "exception_id": ex.get("exception_id", ""),
                    "description": ex.get("description", ""),
                    "required_evidence": ex.get("required_evidence", []),
                }
                for ex in policy.get("exceptions", [])
            ],
        }
    
    # Save JSON
    json_file = Path("benchmark/analysis/phase8e_policy_contract_audit.json")
    with open(json_file, "w") as f:
        json.dump(audit, f, indent=2)
    print(f"✅ Saved: {json_file}")
    
    # Generate markdown
    md = _generate_markdown(audit)
    md_file = Path("benchmark/analysis/phase8e_policy_contract_audit.md")
    with open(md_file, "w") as f:
        f.write(md)
    print(f"✅ Saved: {md_file}")
    
    print("\n✅ Phase 8E-B complete")


def _generate_markdown(audit: dict) -> str:
    """Generate markdown audit."""
    content = """# Phase 8E-B: Policy Registry Contract Audit

## Overview

This audit documents the semantic contract for each policy, including:
- Trigger conditions (applicability)
- Compliance requirements (enforcement)
- Required evidence
- Semantic polarity (violation vs. compliance)

## Key Questions

1. **Can applicability be determined deterministically?**
   - Does the engine have all required facts to evaluate trigger conditions?
   - Which missing facts block applicability determination?

2. **Can compliance be determined separately from applicability?**
   - Once applicable, are enforcement conditions clear?
   - What causes UNKNOWN vs. REVIEW_REQUIRED?

3. **What causes policy status errors?**
   - Are conditions evaluated correctly?
   - Is evidence handling correct?
   - Are thresholds correct?

---

## Per-Policy Contract

"""
    
    for pid in sorted(audit["policies"].keys()):
        p = audit["policies"][pid]
        content += f"""### {pid}: {p['title']}

**Source:** {p['source']} {p['rule']}

**Applicability:**
- Entity types: {', '.join(p['applicability']['entity_types']) or 'Any'}
- Procurement types: {', '.join(p['applicability']['procurement_types']) or 'Any'}
- Notes: {p['applicability']['notes']}

**Required Facts (for applicability):**
```
{json.dumps(p['required_facts'], indent=2)}
```

**Trigger Conditions:**
"""
        
        for tc in p["trigger_conditions"]:
            content += f"""
- **{tc['condition_id']}:** `{tc['expression']}`
  - {tc['description']}
"""
        
        content += f"""
**Compliance Semantics:**
- Compliant action: {p['compliant_action']}
- Violation action: {p['violation_action']}
- Missing info action: {p['missing_action']}
- Authority: {p['required_authority']}

**Required Evidence:**
- {', '.join(p['required_evidence']) if p['required_evidence'] else 'None'}

**Related Policies:**
- {', '.join(p['related_policies']) if p['related_policies'] else 'None'}

**Precedence Notes:**
{p['precedence_notes']}

**Exceptions:**
"""
        
        if p["exceptions"]:
            for ex in p["exceptions"]:
                content += f"""
- **{ex['exception_id']}:** {ex['description']}
  - Evidence: {', '.join(ex['required_evidence'])}
"""
        else:
            content += "- None\n"
        
        content += "\n---\n\n"
    
    # Add critical analysis section
    content += """## Critical Semantic Analysis

### P001: GeM Mandatory
- **Applicability:** Deterministic - requires `gem_availability` fact
- **Semantics:** VIOLATION policy - missing GeM means non-compliant
- **Expected behavior:** 
  - If gem_availability=true → violation detected → FAIL
  - If gem_availability=false → no violation → PASS
  - If gem_availability=UNKNOWN → cannot determine applicability → UNKNOWN

### P003: Purchase Committee
- **Applicability:** Depends on amount thresholds
  - `amount > direct_purchase_limit AND amount <= purchase_committee_ceiling`
- **Enforcement:** Depends on committee status
  - `purchase_committee_formed == true AND purchase_committee_approval == true`
- **Critical question:** What if amount is unknown? What if committee status is unknown?
  - Missing amount → cannot determine applicability → UNKNOWN
  - Applicability TRUE but missing committee → REVIEW_REQUIRED (compliance needed)
  - Applicability TRUE but committee_approval=false → FAIL (mandatory approval missing)

### P007: Limited Tender
- **Applicability:** Value threshold-dependent AND exception must be valid
- **Trigger:** exception_valid_tender AND num_bidders >= 3 AND date_published
- **Issue:** Missing `exception_valid_tender` → UNKNOWN applicability

### P009: E-Publishing
- **Applicability:** Amount > e-pub_threshold AND tenure_type not exempted
- **Enforcement:** `e_publish_done == true`
- **Issue:** Missing `e_publish_done` → REVIEW_REQUIRED (compliance needed)

### P010: E-Procurement
- **Similar to P009:** Threshold-based applicability + enforcement requirement

## Semantic Contract Hypotheses

### Hypothesis 1: Applicability vs. Compliance Confusion

**Problem:** System may be treating applicability check failure (trigger=FALSE) as compliance pass.

**Example - P003:**
- Gold: purchase_committee=TRUE, approval=TRUE → PASS
- Engine: If amount is unknown → applicability can't be determined → UNKNOWN
- Bug: Engine might return PASS when it should return UNKNOWN

**Root Cause:** The _derive_status() function may conflate:
- "Trigger is FALSE because conditions are not met" (policy doesn't apply)
- "Trigger is FALSE because enforcement conditions are not satisfied" (policy applies but violated)

### Hypothesis 2: Missing Facts Handling

**Problem:** System may be treating missing MANDATORY facts as FALSE rather than UNKNOWN.

**Example:** If purchase_committee_formed is null/missing:
- Correct: return UNKNOWN (can't determine applicability)
- Buggy: might return PASS (trigger appears false, so compliant)

### Hypothesis 3: Evidence Sufficiency

**Problem:** System may be treating missing EVIDENCE as FALSE rather than REVIEW_REQUIRED.

**Example:** If committee_minutes are missing:
- Trigger=TRUE (committee exists, approval given)
- Evidence=MISSING (no documentation)
- Correct: return REVIEW_REQUIRED
- Buggy: might return PASS (trigger met, evidence just not in system yet)

---

## Next Steps

1. Verify actual behavior against these hypotheses
2. Trace representative failures to identify exact divergence point
3. Build reference semantic implementation
4. Compare reference against current engine
5. If reference is correct, patch the engine
"""
    
    return content


if __name__ == "__main__":
    main()
