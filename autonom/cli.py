"""Command-line interface for AUTONOM's local, auditable ledger."""
from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path

from autonom.core import Ledger, Policy, spend_allowed


def dollars_to_cents(value: str) -> int:
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("amount must be a decimal dollar value") from exc
    if not amount.is_finite() or amount <= 0 or amount.as_tuple().exponent < -2:
        raise argparse.ArgumentTypeError("amount must be positive with at most two decimal places")
    return int(amount * 100)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autonom", description="Local AUTONOM ledger and policy checks")
    parser.add_argument("--db", default="autonom/ledger.sqlite3", help="SQLite ledger path")
    sub = parser.add_subparsers(dest="command", required=True)

    record = sub.add_parser("record", help="record a revenue or expense event")
    record.add_argument("kind", choices=("revenue", "expense"))
    record.add_argument("amount_cents", type=dollars_to_cents, metavar="USD")
    record.add_argument("--cleared", action="store_true", help="mark cash as cleared")
    record.add_argument("--memo", required=True, help="short audit memo")

    sub.add_parser("report", help="show cleared cash and default allocation")

    check = sub.add_parser("spend-check", help="evaluate a proposed spend without executing it")
    check.add_argument("amount_cents", type=dollars_to_cents, metavar="USD")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    policy = Policy.load()
    policy.validate()
    ledger = Ledger(Path(args.db))

    if args.command == "record":
        ledger.record(args.kind, args.amount_cents, cleared=args.cleared, memo=args.memo)
        state = "cleared" if args.cleared else "uncleared"
        print(f"Recorded {args.kind} of ${args.amount_cents / 100:.2f} ({state}).")
        return 0

    if args.command == "report":
        net = ledger.net_cleared_cents()
        reinvest, reserve = ledger.allocation_cents(policy)
        print(f"Net cleared ledger cash: ${net / 100:.2f}")
        print(f"Reinvestment allocation (80%): ${reinvest / 100:.2f}")
        print(f"Reserve allocation (20%): ${reserve / 100:.2f}")
        print("Note: this ledger is not a tax, accounting, or bank reconciliation system.")
        return 0

    if args.command == "spend-check":
        allowed = spend_allowed(
            cleared_revenue_cents=ledger.net_cleared_cents(),
            requested_spend_cents=args.amount_cents,
            policy=policy,
        )
        print("ALLOWED by local policy" if allowed else "BLOCKED by local policy")
        print("No payment was initiated.")
        return 0 if allowed else 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
