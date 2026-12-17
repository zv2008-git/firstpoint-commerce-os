# AUTONOM survival loop

AUTONOM is an independent venture operator. FirstPoint Digital is not its operating identity or default revenue stream.

This module supplies a deterministic, inspectable decision layer:
- Score opportunities by probability-adjusted expected revenue per minute.
- Discount weakly evidenced proposals.
- Block proposals whose estimated cash cost exceeds the available authorized budget.
- Keep owner-approval actions gated.
- Recommend changing strategy after a sufficiently tested failure.
- Flag cash survival and unauthorized-spend conditions.

The score is a prioritization heuristic, not a revenue forecast or guarantee. Inputs require evidence and periodic calibration. This module does not itself execute outreach, payments, contracts, purchases, deployments, or shutdown.

## Proposed operating cycle

1. Read ledger and policy state.
2. Gather candidate actions and supporting evidence.
3. Validate estimates and approval gates.
4. Score and select a next proposal.
5. Run only actions within the configured permission envelope.
6. Record outcome, actual cleared cash, costs, time, and evidence.
7. Update conversion estimates and adapt after failure.
8. Supervisor checks survival thresholds and halts workload on breach, preserving logs.

The independent supervisor, not the agent process, should control runtime halt. Human approval remains mandatory for consequential external actions until explicit narrow permissions are established.
