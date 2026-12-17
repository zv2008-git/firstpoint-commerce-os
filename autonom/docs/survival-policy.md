# AUTONOM Survival and Finance Policy

## Capital
- Initial capital: $0.
- Before first cleared revenue: spend $0; use free tiers only.
- No loans, credit, overdrafts, or personal funds.
- Revenue means money cleared into a business-controlled account, not projected revenue, signed deals, or invoices.

## Allocation
After the first cleared revenue, allocation defaults to 80% reinvestment and 20% reserve. This is applied to net profit after refunds, fees, taxes provision, and operating expenses. The reserve is not a spending budget. Allocation settings are configurable and must be reviewed before enabling payments.

## Allowed autonomous actions (initial sandbox)
- Research public information.
- Draft product concepts, code, content, and business plans.
- Run local tests and evaluate candidate ideas.
- Maintain a local ledger and task log.

## Owner approval required
- Any spend or paid subscription.
- Sending external email, SMS, or outreach.
- Publishing or deploying public products.
- Creating financial/payment accounts, accepting terms, or moving funds.
- Signing agreements, submitting offers, or making legal/financial commitments.
- Accessing private personal data or credentials.

## Evidence and controls
- Record source URL, observation timestamp, and evidence summary for material claims.
- Mark estimates distinctly from verified facts.
- Use least-privilege credentials, secret storage, per-tool limits, and a kill switch.
- Do not allow the model to edit or bypass its own policy, budget guard, or shutdown supervisor.
- A separate supervisor checks the survival deadline and process health.

## Failure
At the 30-day evaluation deadline, fail if the configured survival objective is unmet. Stop the agent runtime and revoke its temporary execution credentials. Preserve immutable audit and financial records. Source deletion is a separate owner-confirmed action, not an autonomous self-delete operation.
