"""Zero-cost, approval-gated sales pipeline utilities for AUTONOM.

This module scores prospect records and tracks pipeline stages locally. It does
not scrape websites, send messages, make purchases, or sign contracts.
"""
from dataclasses import dataclass

PIPELINE_STAGES = ("researched", "draft_ready", "approved_to_contact", "contacted", "replied", "qualified", "proposal", "won", "lost")

@dataclass(frozen=True)
class Prospect:
    business_name: str
    location: str
    website_url: str = ""
    issue_observed: str = ""
    contact_source: str = ""
    stage: str = "researched"
    fit_score: int = 0

    def validate(self) -> None:
        if not self.business_name.strip():
            raise ValueError("business_name is required")
        if self.stage not in PIPELINE_STAGES:
            raise ValueError(f"stage must be one of: {', '.join(PIPELINE_STAGES)}")
        if not 0 <= self.fit_score <= 100:
            raise ValueError("fit_score must be between 0 and 100")


def score_prospect(has_website: bool, visible_issue: bool, contact_route_found: bool,
                   local_service_business: bool, budget_signal: bool = False) -> int:
    """Return a transparent 0-100 prioritization score, not a revenue forecast."""
    return (20 * bool(has_website) + 30 * bool(visible_issue) +
            20 * bool(contact_route_found) + 20 * bool(local_service_business) +
            10 * bool(budget_signal))


def contact_allowed(stage: str, explicit_approval: bool) -> bool:
    """Only an explicit approval flag and approval stage permit contact."""
    return stage == "approved_to_contact" and explicit_approval is True
