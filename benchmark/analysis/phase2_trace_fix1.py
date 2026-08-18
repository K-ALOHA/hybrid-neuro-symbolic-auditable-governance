import json
from pathlib import Path

from neural_agent import NeuralAgent
from policy.engine.interaction_engine import InteractionEngine
from decision_controller import DecisionController


def flatten(val):
    if isinstance(val, dict) and "value" in val:
        return val["value"]
    return val


def trace_scenario(sid: str):
    base = Path(__file__).resolve().parent / ".." / "inputs" / f"{sid}.json"
    goldp = Path(__file__).resolve().parent / ".." / "gold" / f"{sid}.json"
    inp = json.loads(base.read_text())
    gold = json.loads(goldp.read_text())
    req = inp["input"]["request_text"]

    neural = NeuralAgent().process(req)
    # procurement facts extracted
    facts = neural.get("facts") or neural.get("extraction", {}).get("facts", {})

    # key special fields
    def v(k):
        return flatten(facts.get(k)) if facts is not None else None

    pre_route = v("procurement_route")
    purchase_committee_formed = v("purchase_committee_formed")
    purchase_committee_approval = v("purchase_committee_approval")
    amount = v("amount") or neural.get("extraction", {}).get("amount") or neural.get("amount")
    tender_mode = v("tender_mode")

    ie = InteractionEngine()
    ie_result = ie.evaluate(facts)

    post_route = ie_result.get("procurement_route")

    # PolicyEngine results
    policy_results = ie_result.get("policy_results", [])

    # DecisionController
    parsed = {"amount_usd": amount, "department": inp.get("context", {}).get("department")}
    dc = DecisionController()
    decision = dc.evaluate(neural, {}, {}, parsed, policy_evaluation=ie_result)

    out = {
        "scenario": sid,
        "request_text": req,
        "gold_route": gold.get("ground_truth", {}).get("procurement_route"),
        "gold_decision": gold.get("ground_truth", {}).get("final_decision"),
        "neural_extraction": {
            "procurement_route_before_interaction": pre_route,
            "purchase_committee_formed": purchase_committee_formed,
            "purchase_committee_approval": purchase_committee_approval,
            "amount": amount,
            "tender_mode": tender_mode,
            "all_facts": facts,
        },
        "interaction": {
            "procurement_route_after_interaction": post_route,
            "interaction_proc_facts": ie_result.get("facts_used"),
            "policy_results": policy_results,
        },
        "final": {
            "predicted_route": ie_result.get("procurement_route"),
            "predicted_decision": decision.get("decision"),
            "decision_payload": decision,
        },
    }
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    for s in ["S024", "S034", "S044", "S054", "S064"]:
        trace_scenario(s)
        print("\n---\n")
