from policy.engine.policy_engine import PolicyEngine

engine = PolicyEngine()
facts = {
    "amount": 180000,
    "entity": "central_government",
    "procurement_type": "goods",
    "gem_availability": False,
    "procurement_route": "purchase_committee",
    "purchase_committee_formed": True,
    "purchase_committee_approval": False,
}
p002 = engine.evaluate_one("P002", facts, evidence=[], domain="procurement")
print(f'P002 Status: {p002["status"]}')
print(f'P002 Trigger: {p002["trigger_result"]}')
print(f'P002 Satisfied: {p002["satisfied_conditions"]}')
print(f'P002 Failed: {p002["failed_conditions"]}')
print(f'P002 Explanation: {p002["explanation"]}')
