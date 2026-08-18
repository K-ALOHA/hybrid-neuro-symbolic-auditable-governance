#!/usr/bin/env python3
"""Independent integrity validation for the 100-scenario benchmark."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "inputs"
GOLD = ROOT / "gold"
ANALYSIS = ROOT / "analysis"
MANIFEST = ANALYSIS / "frozen_30_manifest.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure(cond: bool, msg: str):
    if not cond:
        raise AssertionError(msg)


def main() -> None:
    active = {f"S{i:03d}" for i in range(1, 101)}
    input_files = sorted(INPUTS.glob("S*.json"))
    gold_files = sorted(GOLD.glob("S*.json"))
    input_ids = {p.stem for p in input_files}
    gold_ids = {p.stem for p in gold_files}

    ensure(len(input_files) == 100, f"Expected 100 input files, found {len(input_files)}")
    ensure(len(gold_files) == 100, f"Expected 100 gold files, found {len(gold_files)}")
    ensure(input_ids == active, "Active input scenario IDs must be exactly S001-S100")
    ensure(gold_ids == active, "Active gold scenario IDs must be exactly S001-S100")

    ensure(all(p.stem in active for p in input_files), "Input file set includes extra scenario IDs")
    ensure(all(p.stem in active for p in gold_files), "Gold file set includes extra scenario IDs")

    manifest = json.loads(MANIFEST.read_text())
    for sid in [f"S{i:03d}" for i in range(1, 31)]:
        ensure(sid in manifest, f"Missing frozen hash record for {sid}")
        in_hash = sha256(INPUTS / f"{sid}.json")
        gold_hash = sha256(GOLD / f"{sid}.json")
        ensure(in_hash == manifest[sid]["input_sha256"], f"Frozen input hash mismatch for {sid}")
        ensure(gold_hash == manifest[sid]["gold_sha256"], f"Frozen gold hash mismatch for {sid}")

    # NOTE: procurement_route in context is the SUBMITTED/CLAIMED route (part of the input),
    # not a gold answer. The frozen S001-S030 all include it. It is NOT answer leakage.
    # Gold answers are in the gold file under ground_truth.
    # Forbidden fields are those that reveal the EVALUATION OUTCOME, not the submitted route.
    FORBIDDEN_IN_CONTEXT = {"final_decision", "policy_statuses", "applicable_policies",
                            "ground_truth", "policy_evaluations", "gold_route", "gold_decision",
                            "expected_route", "expected_decision", "correct_policy"}

    for sid in sorted(active):
        ensure((INPUTS / f"{sid}.json").exists(), f"Missing input file for {sid}")
        ensure((GOLD / f"{sid}.json").exists(), f"Missing gold file for {sid}")
        input_obj = json.loads((INPUTS / f"{sid}.json").read_text())
        gold_obj = json.loads((GOLD / f"{sid}.json").read_text())
        ensure(input_obj["scenario_id"] == sid, f"Scenario ID mismatch in input for {sid}")
        ensure(gold_obj["scenario_id"] == sid, f"Scenario ID mismatch in gold for {sid}")

        ctx = input_obj.get("context", {})
        leaked = FORBIDDEN_IN_CONTEXT.intersection(ctx.keys())
        ensure(not leaked, f"Answer fields present in context for {sid}: {sorted(leaked)}")
        ensure("amount" in ctx, f"Context missing amount for {sid}")
        ensure("request_text" in input_obj.get("input", {}), f"Missing request text for {sid}")
        ensure(len(str(input_obj["input"]["request_text"]).strip()) > 30, f"Request text too short for {sid}")

        gt = gold_obj.get("ground_truth", {})
        # Provenance is only required for S031-S100 (new scenarios); frozen S001-S030 predate this field.
        if int(sid[1:]) >= 31:
            ensure(isinstance(gt.get("provenance"), dict), f"No provenance in gold for {sid}")
        ensure(gt.get("final_decision") in {"PROCEED","REJECT","ESCALATE","INSUFFICIENT_EVIDENCE","CONDITIONALLY_ALLOWED"}, f"Invalid final_decision in gold for {sid}")
        ensure(bool(gt.get("applicable_policies")), f"No applicable_policies in gold for {sid}")

    ensure(len(input_ids) == len(input_files), "Duplicate input IDs found")
    ensure(len(gold_ids) == len(gold_files), "Duplicate gold IDs found")

    for p in input_files:
        text = json.loads(p.read_text())["input"]["request_text"]
        lower = text.lower()
        ensure("amount notation" not in lower and "procurement request rs" not in lower
               and "route determination for rs" not in lower, f"Generic placeholder input found in {p.name}")

    for p in input_files + gold_files:
        json.loads(p.read_text())

    print("BENCHMARK_100_INTEGRITY=PASS")
    print(f"Inputs={len(input_files)} Gold={len(gold_files)}")
    print("S001-S030 frozen reference set verified; S031-S100 active and policy-derived.")


if __name__ == "__main__":
    main()
