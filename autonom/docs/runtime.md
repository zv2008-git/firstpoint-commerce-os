# AUTONOM runtime shell

This runtime provides a durable, one-cycle-at-a-time foundation.

## Current behavior
- Appends heartbeat and decision events to SQLite.
- Queues a selected opportunity for review or work.
- Routes proposals marked approval-required to `pending_approval`.
- Journals planner failures instead of silently dropping them.
- Runs one bounded cycle per process invocation.
- Keeps external execution disabled. It does not send messages, make purchases, create accounts, sign contracts, move money, publish, or deploy.

## Run
From the repository root:

```bash
python -m autonom.runtime
python -m unittest discover -s autonom/tests
```

A boot invocation records a heartbeat. A planner is deliberately not connected by default.

## Scheduling and next integration
A host scheduler (GitHub Actions, a local scheduler, or a dedicated worker) should invoke the one-shot process. The scheduler must be configured with a maximum runtime, retries, logs, and an operator-controlled stop switch. Avoid an in-process infinite loop because an external supervisor needs to preserve logs and enforce the survival deadline.

Next integration points, in order:
1. Approved model/planner provider with key held in runtime secrets, not source.
2. Read-only research tools and provenance attached to every opportunity.
3. Approval queue with owner-facing review interface.
4. Narrowly scoped executor only after policy and legal review.
5. External supervisor, monitoring, and scheduled wake-up.

AUTONOM is not deployed or earning revenue through this module. This is infrastructure, not a claim of live autonomy.
