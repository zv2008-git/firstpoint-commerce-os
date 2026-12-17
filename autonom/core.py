"""Small, auditable AUTONOM finance ledger and policy guard (stdlib only)."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

DEFAULT_POLICY = Path(__file__).parent / "config" / "policy.json"

@dataclass(frozen=True)
class Policy:
    starting_capital_usd: float = 0.0
    pre_revenue_spend_limit_usd: float = 0.0
    reinvestment_fraction_of_net_profit: float = 0.8
    reserve_fraction_of_net_profit: float = 0.2
    debt_allowed: bool = False

    @classmethod
    def load(cls, path: Path = DEFAULT_POLICY) -> "Policy":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})

    def validate(self) -> None:
        if self.starting_capital_usd != 0:
            raise ValueError("AUTONOM bootstrap must start at $0.")
        if self.pre_revenue_spend_limit_usd != 0:
            raise ValueError("Pre-revenue spend limit must remain $0.")
        if self.debt_allowed:
            raise ValueError("Debt is prohibited.")
        if abs(self.reinvestment_fraction_of_net_profit + self.reserve_fraction_of_net_profit - 1.0) > 1e-9:
            raise ValueError("Reinvestment and reserve fractions must sum to 1.")
        if not 0 <= self.reinvestment_fraction_of_net_profit <= 1:
            raise ValueError("Reinvestment fraction must be between 0 and 1.")
        if not 0 <= self.reserve_fraction_of_net_profit <= 1:
            raise ValueError("Reserve fraction must be between 0 and 1.")

class Ledger:
    def __init__(self, db_path: str | Path = "autonom/ledger.sqlite3") -> None:
        self.db_path = str(db_path)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('revenue','expense')), amount_cents INTEGER NOT NULL CHECK(amount_cents > 0), cleared INTEGER NOT NULL CHECK(cleared IN (0,1)), memo TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def record(self, kind: str, amount_cents: int, *, cleared: bool, memo: str) -> None:
        if kind not in {"revenue", "expense"}:
            raise ValueError("kind must be revenue or expense")
        if amount_cents <= 0:
            raise ValueError("amount_cents must be positive")
        if not memo.strip():
            raise ValueError("memo is required")
        with self._connect() as db:
            db.execute("INSERT INTO events(kind, amount_cents, cleared, memo) VALUES(?,?,?,?)", (kind, amount_cents, int(cleared), memo.strip()))

    def net_cleared_cents(self) -> int:
        with self._connect() as db:
            row = db.execute("SELECT COALESCE(SUM(CASE WHEN kind='revenue' THEN amount_cents ELSE -amount_cents END),0) FROM events WHERE cleared=1").fetchone()
        return int(row[0])

    def allocation_cents(self, policy: Policy) -> tuple[int, int]:
        net = max(0, self.net_cleared_cents())
        reinvest = int(net * policy.reinvestment_fraction_of_net_profit)
        reserve = net - reinvest
        return reinvest, reserve


def spend_allowed(*, cleared_revenue_cents: int, requested_spend_cents: int, policy: Policy) -> bool:
    """Policy decision only; it does not execute a payment."""
    policy.validate()
    if requested_spend_cents <= 0:
        return False
    if cleared_revenue_cents <= 0:
        return requested_spend_cents <= int(policy.pre_revenue_spend_limit_usd * 100)
    # This scaffold limits spend to the reinvestment portion of positive cleared cash.
    budget = int(max(0, cleared_revenue_cents) * policy.reinvestment_fraction_of_net_profit)
    return requested_spend_cents <= budget
