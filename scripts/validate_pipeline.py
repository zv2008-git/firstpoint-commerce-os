#!/usr/bin/env python3
"""Validate FirstPoint's public-safe CSV pipeline files."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "data/leads.csv": {"lead_id", "county", "address", "source_url", "retrieved_at", "status"},
    "data/buyers.csv": {"buyer_id", "company", "source_url", "date_verified", "status"},
    "data/transactions.csv": {"transaction_id", "lead_id", "buyer_id", "assignment_fee_received", "receipt_date", "status"},
}

def main() -> int:
    errors: list[str] = []
    for relative, required in REQUIRED.items():
        path = ROOT / relative
        if not path.exists():
            errors.append(f"Missing file: {relative}")
            continue
        try:
            with path.open(newline="", encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                fields = set(reader.fieldnames or [])
                missing = required - fields
                if missing:
                    errors.append(f"{relative}: missing columns {', '.join(sorted(missing))}")
                for line, row in enumerate(reader, start=2):
                    if relative.endswith("leads.csv") and row.get("lead_id"):
                        if row.get("county") and row["county"] not in {
                            "Travis", "Williamson", "Hays", "Bastrop", "Bell", "Burnet", "Caldwell"
                        }:
                            errors.append(f"{relative}:{line}: county outside approved target area")
        except (OSError, csv.Error) as exc:
            errors.append(f"{relative}: {exc}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Pipeline CSV schemas validated.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
