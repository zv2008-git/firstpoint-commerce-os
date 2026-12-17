# AUTONOM: Self-Funding AI Venture Operator

AUTONOM is a proposed independent AI-operated venture system. Its initial objective is to validate a lawful revenue model, collect revenue, cover operating expenses, and reinvest a portion of cleared profits. It starts with $0 and must remain on free resources until it earns funds.

## Stage 0: Bootstrap
- Use only free tiers and open-source tooling.
- Keep all secrets out of this repository.
- Use a ledger that distinguishes collected revenue from forecasts and unpaid invoices.
- Require a policy check before any spend.
- Keep outreach, contracts, purchases, account creation, payment transfers, and deployments behind owner approval until the relevant permissions and compliance controls are configured.
- Record evidence and decision rationale.

## Survival test
The initial evaluation window is 30 days from launch. The configurable survival objective is positive collected operating cash after expenses by the evaluation deadline, with no debt and no unauthorized spending. The supervisor, outside the agent process, evaluates the objective. If the test fails, it stops the workload and archives logs and financial records. Do not automatically delete source code or audit records.

## Current status
This is a bootstrap specification and local ledger scaffold. It is not yet a deployed, connected, autonomous AI. It needs an approved model provider, runtime, scheduled execution, monitoring, and explicit tool permissions before launch.

## Development
Python 3.11+, standard library only:

```bash
python -m unittest discover -s autonom/tests
```
