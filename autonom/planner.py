"""OpenAI Responses API research planner. Produces candidate tasks, never executes them."""
from __future__ import annotations

import json
import os
from typing import Iterable

from autonom.survival_loop import ActionClass, Opportunity

MISSION = """AUTONOM is an independent, $0-start AI venture seeking a lawful path to first
cleared revenue and sustainable cashflow. It is not FirstPoint Digital. No debt, no
pre-revenue spend, no misrepresentation, no spam, no deceptive or illegal activity.
Do not assume an owner has approved outreach, account creation, payments, contracts,
deployments, or external actions. Research and internal preparation only. Favor specific,
verifiable, low-cost ideas that can realistically convert to collected revenue. Distinguish
facts from estimates and attach source URLs and rationale in the returned evidence field."""


def build_opportunities(*, max_items: int = 5) -> list[Opportunity]:
    """Ask configured model with web search to identify revenue opportunities."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured in the runtime environment.")
    from openai import OpenAI

    model = os.getenv("AUTONOM_MODEL", "gpt-6.3-astra")
    client = OpenAI(api_key=api_key, timeout=45.0, max_retries=1)
    response = client.responses.create(
        model=model,
        tools=[{"type": "web_search"}],
        instructions=(
            "You are AUTONOM's research planner. " + MISSION + "\n"
            "Return JSON only with an array named opportunities. Each item must have: "
            "name (short task), action_class (research/build/offer/follow_up/rest), "
            "expected_revenue_cents (integer estimate, 0 if research-only), probability "
            "(0..1), time_cost_minutes (positive integer), cash_cost_cents (integer), "
            "evidence_strength (0..1), approval_required (boolean), evidence (short "
            "rationale with URLs). Provide no more than " + str(max_items) + " items. "
            "Every proposed task must be internal research or preparation. Mark approval_required "
            "true for any external contact, public launch, account creation, purchase, contract, "
            "money movement, or action with real-world consequence. Never recommend spending "
            "before cleared revenue. Do not invent evidence or claim revenue has been earned."
        ),
        input=(
            "Research the best next steps for AUTONOM's first lawful revenue. Assess current "
            "real opportunities using web search. Prefer one clear business model and practical "
            "steps, not generic lists. Output the JSON object."
        ),
        text={"format": {"type": "json_object"}},
        store=False,
    )
    try:
        payload = json.loads(response.output_text)
        items = payload["opportunities"]
    except (ValueError, KeyError, TypeError) as exc:
        raise RuntimeError("Planner returned malformed JSON or missing opportunities.") from exc
    if not isinstance(items, list) or len(items) > max_items:
        raise RuntimeError("Planner returned an invalid opportunity list.")
    results: list[Opportunity] = []
    allowed = {x.value for x in ActionClass}
    for raw in items:
        if not isinstance(raw, dict):
            raise RuntimeError("Planner opportunity must be an object.")
        action = raw.get("action_class")
        if action not in allowed:
            raise RuntimeError("Planner used an unsupported action class.")
        results.append(Opportunity(
            name=str(raw["name"])[:160],
            action_class=ActionClass(action),
            expected_revenue_cents=int(raw["expected_revenue_cents"]),
            probability=float(raw["probability"]),
            time_cost_minutes=int(raw["time_cost_minutes"]),
            cash_cost_cents=int(raw.get("cash_cost_cents", 0)),
            evidence_strength=float(raw["evidence_strength"]),
            approval_required=bool(raw["approval_required"]),
        ))
    return results
