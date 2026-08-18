"""
Detailed analysis of P002, P003 route applicability vs threshold-based route selection.
"""
import json
from pathlib import Path
from policy.engine.policy_engine import PolicyEngine

root = Path(__file__).resolve().parents[2]

# Load policies
engine = PolicyEngine()

# Find P002 and P003
p002 = None
p003 = None
for policy in engine.policies:
    if policy['policy_id'] == 'P002':
        p002 = policy
    elif policy['policy_id'] == 'P003':
        p003 = policy

print("="*80)
print("P002 (Direct Purchase Compliance)")
print("="*80)
print(f"Title: {p002['title']}")
print(f"Applicability: {p002.get('applicability', {})}")
print(f"Trigger conditions:")
for cond in p002['trigger_conditions']:
    print(f"  {cond['condition_id']}: {cond['expression']}")
print()

print("="*80)
print("P003 (Purchase Committee Process Compliance)")
print("="*80)
print(f"Title: {p003['title']}")
print(f"Applicability: {p003.get('applicability', {})}")
print(f"Trigger conditions:")
for cond in p003['trigger_conditions']:
    print(f"  {cond['condition_id']}: {cond['expression']}")
print()

print("="*80)
print("ROUTE POLICY SCOPE RULES (from InteractionEngine)")
print("="*80)
print("""
According to interaction_engine.py _route_policy_scope():
- P002 (direct_purchase): DIRECT_PURCHASE route
- P003 (purchase_committee): PURCHASE_COMMITTEE route
- P005 (standard_bidding): STANDARD_BIDDING route
- P006 (open_tender): OPEN_TENDER route
- P007 (limited_tender): LIMITED_TENDER route
- P008 (single_tender): SINGLE_TENDER route
- P009 (e_publishing): All routes except direct_purchase
- P010 (e_procurement): All routes except direct_purchase

Route selection flow (interaction_engine.py evaluate()):
1. Normalize procurement_route from facts
2. If explicit direct_purchase and amount > limit, clear it
3. If no route or unknown, select via threshold:
   - amount <= 25k: direct_purchase
   - amount <= 250k: purchase_committee
   - amount < 2.5M: standard_bidding
   - amount >= 2.5M: open_tender (then check limited/single separately)
""")

print("="*80)
print("SCENARIO ANALYSIS")
print("="*80)

thresholds = engine.thresholds
dp_limit = thresholds.get('direct_purchase_limit', {}).get('value', 25000)
pc_ceiling = thresholds.get('purchase_committee_ceiling', {}).get('value', 250000)
open_threshold = thresholds.get('open_tender_threshold', {}).get('value', 2500000)

scenarios = {
    'S064': 2500000,
    'S074': 800000,
    'S084': 500000,
    'S094': 350000,
}

for sid, amt in sorted(scenarios.items(), key=lambda x: -x[1]):
    print(f"\n{sid}: ₹{amt}")
    print(f"  Request: 'Direct purchase without quotation' + amount {amt}")
    print(f"  Extracted route: None (no explicit route phrase)")
    
    # Predicted route
    if amt >= open_threshold:
        pred_route = 'open_tender'
    elif amt > pc_ceiling:
        pred_route = 'standard_bidding'
    elif amt > dp_limit:
        pred_route = 'purchase_committee'
    else:
        pred_route = 'direct_purchase'
    print(f"  Predicted route (threshold-based): {pred_route}")
    print(f"  Predicted applicable policies: P005, P006, P009, P010")
    
    print(f"  Gold route: purchase_committee")
    print(f"  Gold applicable policies: P002, P003")
    
    print(f"  DISCREPANCY ANALYSIS:")
    print(f"    - Request claims direct_purchase (explicit phrase)")
    print(f"    - But amount {amt} > direct_purchase_limit ({dp_limit})")
    print(f"    - Gold expects route=purchase_committee (policy P003 scope)")
    print(f"    - Our threshold-based route: {pred_route}")
    print(f"    - These amounts should fall under P003 (purchase_committee) per policy scope")
