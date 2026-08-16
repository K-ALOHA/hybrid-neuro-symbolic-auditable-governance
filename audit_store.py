"""
Persistent append-only audit storage for governance runs.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class PersistentAuditStore:
    """Append-only JSONL audit store with hash chaining."""

    def __init__(self, path: str = "audit/audit_records.jsonl") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.touch()

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    @staticmethod
    def _stable_json(payload: dict[str, Any]) -> str:
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)

    def _last_hash(self) -> str:
        last = ""
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    last = line
        if not last:
            return "GENESIS"
        try:
            parsed = json.loads(last)
            return str(parsed.get("record_hash", "GENESIS"))
        except json.JSONDecodeError:
            return "GENESIS"

    def append(self, payload: dict[str, Any]) -> dict[str, Any]:
        prev_hash = self._last_hash()
        canonical = self._stable_json(payload)
        digest = hashlib.sha256(f"{prev_hash}|{canonical}".encode("utf-8")).hexdigest()
        record = {
            **payload,
            "persisted_at": self._now(),
            "prev_hash": prev_hash,
            "record_hash": f"0x{digest}",
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def read_all(self, limit: int | None = None) -> list[dict[str, Any]]:
        """Return persisted audit records in reverse chronological order."""
        rows: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        rows.reverse()  # newest first in UI
        if limit is not None:
            return rows[:limit]
        return rows

    def verify_chain(self) -> tuple[bool, list[str]]:
        """Verify hash chain integrity across all records."""
        errors: list[str] = []
        prev_hash = "GENESIS"
        with self.path.open("r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    errors.append(f"Line {line_no}: invalid JSON")
                    continue
                if record.get("prev_hash") != prev_hash:
                    errors.append(f"Line {line_no}: prev_hash mismatch")
                canonical = {k: v for k, v in record.items() if k not in ("persisted_at", "prev_hash", "record_hash")}
                digest = hashlib.sha256(f"{prev_hash}|{self._stable_json(canonical)}".encode()).hexdigest()
                expected = f"0x{digest}"
                if record.get("record_hash") != expected:
                    errors.append(f"Line {line_no}: record_hash mismatch")
                prev_hash = record.get("record_hash", "GENESIS")
        return len(errors) == 0, errors


_STORE = PersistentAuditStore()


def get_audit_store() -> PersistentAuditStore:
    return _STORE

