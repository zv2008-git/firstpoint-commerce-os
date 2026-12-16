# FirstPoint Commerce OS

Desk-based Texas real estate contract-assignment research and pipeline system.

## Scope
- Target counties: Travis, Williamson, Hays, Bastrop, Bell, Burnet, Caldwell.
- Goal tracking: assignment fees actually collected toward $10,000.
- Zero-dollar operating budget unless an expense receives explicit approval.
- Research and screening are informational. No legal, title, payoff, condition, or ownership assumptions are treated as verified without primary evidence.

## Operating boundaries
- No seller outreach, calls, texts, mail, offers, contracts, signatures, earnest money, paid data, subscriptions, or other spending without explicit owner approval.
- Routine nonbinding buyer qualification emails are allowed only under the separate standing instructions in the connected daily pipeline, and only when commercial-email compliance requirements are met.
- Never claim ownership, a contract, verified equity, a current payoff, buyer qualification, or property availability without supporting evidence.
- Disclose equitable interest and comply with applicable Texas law before marketing or assigning any contractual interest.
- Escalate legal documents, title/payoff issues, deadlines, offers, and transaction commitments for attorney/title review and owner approval.

## Repository structure
- `data/`: public-safe, non-personal starter datasets and schemas.
- `docs/`: workflow and underwriting methodology.
- `scripts/`: validation and analysis utilities.
- `.github/workflows/`: scheduled repository checks.

## Quick start
Use Python 3.11+.

```bash
python scripts/validate_pipeline.py
```

No credentials, secrets, seller personal data, or private email contents belong in this public repository. The repository should be switched to private in GitHub settings before any sensitive operational data is added.
