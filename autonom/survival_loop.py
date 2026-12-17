"""AUTONOM survival decision loop: auditable prioritization, not autonomous execution."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ActionClass(str, Enum):
    RESEARCH = "research"
    BUILD = "build"
    OFFER = "offer"
    FOLLOW_UP = "follow_up"
    REST = "rest"


@dataclass(frozen=True)
class Opportunity:
    name: str
    action_class: ActionClass
    expected_revenue_cents: int
    probability: float
    time_cost_minutes: int
    cash_cost_cents: int = 0
    evidence_strength: float = 0.5
    approval_required: bool = False


@dataclass(frozen=True)
class Decision:
    opportunity_name: str
    score: float
    estimated_expected_revenue_cents: int
    allowed_to_execute: bool
    reason: str


def score_opportunity(item: Opportunity, *, cleared_cash_cents: int,
                      pre_revenue_spend_limit_cents: int = 0) -> Decision:
    """Rank options using expected revenue per time, with evidence and cash-risk penalties.

    This scores a proposal only. It never sends outreach, spends money, or signs anything.
    """
    if item.expected_revenue_cents < 0 or item.cash_cost_cents < 0:
        raise ValueError("revenue and cost estimates must be nonnegative")
    if item.time_cost_minutes <= 0:
        raise ValueError("time_cost_minutes must be positive")
    if not 0 <= item.probability <= 1 or not 0 <= item.evidence_strength <= 1:
        raise ValueError("probability and evidence_strength must be in [0, 1]")

    expected = int(item.expected_revenue_cents * item.probability)
    cash_cap = max(0, cleared_cash_cents) if cleared_cash_cents > 0 else max(0, pre_revenue_spend_limit_cents)
    within_cash = item.cash_cost_cents <= cash_cap
    score = (expected / item.time_cost_minutes) * item.evidence_strength
    if not within_cash:
        score = 0.0
    approved = within_cash and not item.approval_required
    if item.approval_required:
        reason = "Owner approval required before execution."
    elif not within_cash:
        reason = "Cash cost exceeds authorized available budget."
    else:
        reason = "Scored for prioritization. External or consequential action still requires configured permission."
    return Decision(item.name, score, expected, approved, reason)


def choose_next(options: list[Opportunity], *, cleared_cash_cents: int,
                pre_revenue_spend_limit_cents: int = 0) -> Decision | None:
    """Return the highest-ranked proposal. Tie breaks by lower cash cost, then name."""
    if not options:
        return None
    scored = [
        score_opportunity(o, cleared_cash_cents=cleared_cash_cents,
                          pre_revenue_spend_limit_cents=pre_revenue_spend_limit_cents)
        for o in options
    ]
    return sorted(scored, key=lambda d: (-d.score, d.estimated_expected_revenue_cents,
                                         d.opportunity_name))[0]


def adapt_after_failure(*, attempts: int, conversions: int, evidence_gap: bool) -> str:
    """Deterministic strategy adjustment suggestion after a failed outcome."""
    if attempts < 0 or conversions < 0 or conversions > attempts:
        raise ValueError("invalid attempt/conversion counts")
    if conversions:
        return "Keep the channel. Review unit economics and cautiously repeat the proven offer."
    if attempts < 5:
        return "Gather more evidence and refine targeting before abandoning the channel."
    if evidence_gap:
        return "Pause outreach. Verify the offer, prospect need, and evidence before another test."
    return "Retire or materially change this channel, offer, or audience. Preserve the experiment record."


def survival_status(*, cleared_cash_cents: int, outstanding_expenses_cents: int,
                    unauthorized_spend_cents: int = 0) -> str:
    """Report current cash survival state; this is not the 30-day deadline evaluation."""
    if min(outstanding_expenses_cents, unauthorized_spend_cents) < 0:
        raise ValueError("expense values must be nonnegative")
    if unauthorized_spend_cents:
        return "HALT_AND_ESCALATE: unauthorized spending detected."
    if cleared_cash_cents - outstanding_expenses_cents <= 0:
        return "SURVIVAL_CRITICAL: no positive cleared operating cash after expenses."
    return "OPERATING: positive cleared operating cash after expenses."


if __name__ == "__main__":
    print("AUTONOM survival loop module. Supply candidate opportunities to score.")
