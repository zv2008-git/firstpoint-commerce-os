#!/usr/bin/env python3
"""Conservative MAO calculator. Missing or negative inputs are rejected."""
from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class UnderwritingInputs:
    arv: float
    repairs: float
    buyer_costs: float
    buyer_min_profit: float
    assignment_fee: float
    seller_closing_costs: float


def calculate_mao(values: UnderwritingInputs) -> float:
    fields = {
        "ARV": values.arv,
        "repairs": values.repairs,
        "buyer costs": values.buyer_costs,
        "buyer minimum profit": values.buyer_min_profit,
        "assignment fee": values.assignment_fee,
        "seller closing costs": values.seller_closing_costs,
    }
    for label, amount in fields.items():
        if amount is None:
            raise ValueError(f"{label} is required. MAO withheld.")
        if amount < 0:
            raise ValueError(f"{label} must not be negative.")
    if values.arv <= 0:
        raise ValueError("ARV must be greater than zero. MAO withheld.")

    return (
        values.arv
        - values.repairs
        - values.buyer_costs
        - values.buyer_min_profit
        - values.assignment_fee
        - values.seller_closing_costs
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Calculate an illustrative maximum allowable offer from verified inputs."
    )
    parser.add_argument("--arv", type=float, required=True)
    parser.add_argument("--repairs", type=float, required=True)
    parser.add_argument("--buyer-costs", type=float, required=True)
    parser.add_argument("--buyer-min-profit", type=float, required=True)
    parser.add_argument("--assignment-fee", type=float, required=True)
    parser.add_argument("--seller-closing-costs", type=float, required=True)
    args = parser.parse_args()

    try:
        mao = calculate_mao(
            UnderwritingInputs(
                arv=args.arv,
                repairs=args.repairs,
                buyer_costs=args.buyer_costs,
                buyer_min_profit=args.buyer_min_profit,
                assignment_fee=args.assignment_fee,
                seller_closing_costs=args.seller_closing_costs,
            )
        )
    except ValueError as exc:
        parser.error(str(exc))

    print(f"Illustrative MAO: ${mao:,.2f}")
    if mao <= 0:
        print("STOP: Inputs produce no positive offer price.")
        return 2
    print("Review all inputs and contract/title constraints before any offer.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
