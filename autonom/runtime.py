"""Persistent AUTONOM runtime shell. Plans and records; no external actions execute here."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

from autonom.survival_loop import Decision, Opportunity, choose_next

DEFAULT_DB = Path("autonom/data/runtime.sqlite3")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class RuntimeStore:
    """Append-only event journal and task queue backed by SQLite."""

    def __init__(self, db_path: str | Path = DEFAULT_DB) -> None:
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                action_class TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending_approval','queued','completed','failed','blocked')),
                decision_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )""")

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def append_event(self, event_type: str, payload: dict) -> None:
        if not event_type.strip():
            raise ValueError("event_type is required")
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        with self._connect() as db:
            db.execute("INSERT INTO events(event_type,payload_json,created_at) VALUES(?,?,?)",
                       (event_type, encoded, utc_now()))

    def queue_decision(self, opportunity: Opportunity, decision: Decision) -> int:
        status = "pending_approval" if opportunity.approval_required else "queued"
        now = utc_now()
        payload = asdict(decision)
        with self._connect() as db:
            cur = db.execute(
                "INSERT INTO tasks(name,action_class,status,decision_json,created_at,updated_at) VALUES(?,?,?,?,?,?)",
                (opportunity.name, opportunity.action_class.value, status,
                 json.dumps(payload, sort_keys=True), now, now))
            task_id = int(cur.lastrowid)
            db.execute("INSERT INTO events(event_type,payload_json,created_at) VALUES(?,?,?)",
                       ("decision_queued", json.dumps({"task_id": task_id, "status": status,
                        "decision": payload}, sort_keys=True), now))
        return task_id

    def heartbeat(self, status: str, details: dict | None = None) -> None:
        self.append_event("heartbeat", {"status": status, "details": details or {}})

    def pending_tasks(self) -> list[dict]:
        with self._connect() as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("SELECT * FROM tasks WHERE status IN ('queued','pending_approval') ORDER BY id").fetchall()
        return [dict(row) for row in rows]


class Runtime:
    """Run one bounded decision cycle per invocation. External actions remain disabled."""

    def __init__(self, store: RuntimeStore) -> None:
        self.store = store

    def cycle(self, planner: Callable[[], Iterable[Opportunity]], *, cleared_cash_cents: int,
              pre_revenue_spend_limit_cents: int = 0) -> dict:
        started = utc_now()
        self.store.heartbeat("cycle_started", {"started_at": started})
        try:
            opportunities = list(planner())
            decision = choose_next(opportunities, cleared_cash_cents=cleared_cash_cents,
                                   pre_revenue_spend_limit_cents=pre_revenue_spend_limit_cents)
            if decision is None:
                result = {"status": "idle", "selected": None, "task_id": None}
            else:
                selected = next(item for item in opportunities if item.name == decision.opportunity_name)
                task_id = self.store.queue_decision(selected, decision)
                result = {"status": "planned", "selected": decision.opportunity_name,
                          "task_id": task_id, "score": decision.score,
                          "approval_required": selected.approval_required,
                          "external_execution": "disabled"}
            self.store.heartbeat("cycle_finished", result)
            return result
        except Exception as exc:
            # Keep error details in the journal. Caller receives a bounded failure result.
            failure = {"status": "error", "error_type": type(exc).__name__, "message": str(exc)}
            self.store.heartbeat("cycle_failed", failure)
            return failure


def main() -> None:
    """One-shot runtime heartbeat. Connect a planner only through explicit configuration."""
    store = RuntimeStore()
    store.heartbeat("runtime_boot", {"planner_connected": False, "external_execution": False})
    print(json.dumps({"status": "booted", "planner_connected": False,
                      "external_execution": False, "db_path": store.db_path}, sort_keys=True))


if __name__ == "__main__":
    main()
