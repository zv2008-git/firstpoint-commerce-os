# Model planner and scheduled cycle

AUTONOM's model planner uses the OpenAI Responses API with built-in web search to prepare candidate opportunities. It returns validated proposal objects to the existing scoring loop. It is not an executor.

## Required configuration
- GitHub repository secret: `OPENAI_API_KEY`
- Optional GitHub Actions repository variable: `AUTONOM_MODEL`. Defaults to `gpt-6.3-astra` in code.
- GitHub Actions enabled on the repository.

The API key is only read from the runner's secret environment. Never commit it to source, workflow files, issue comments, or artifacts. API use incurs charges according to the account's pricing and available credits. The workflow has no explicit budget enforcement on the provider account, so configure an API spending limit before enabling the secret.

## Schedule
The workflow is scheduled daily at 15:00 UTC and supports manual dispatch. It has an eight-minute job timeout, records its planning result, attempts to persist the SQLite journal through GitHub Actions cache, and archives the journal for 30 days.

Cache restoration is best-effort rather than a guaranteed durable database. For production, move state to a managed database with backup and access controls.

## Permission model
This scheduled cycle performs web research and internal task planning only. It has read-only repository permissions. It does not send outreach, create accounts, purchase, sign, publish, deploy, or move funds. Any proposed external action remains flagged for owner approval.

## Bring-up checklist
1. Add the `OPENAI_API_KEY` repository secret in GitHub Settings > Secrets and variables > Actions.
2. Set an API spending cap on the provider account.
3. Optionally set `AUTONOM_MODEL` repository variable.
4. Run the workflow manually once and inspect the run logs and archived journal.
5. Review the proposed tasks before granting any additional permissions.

The scheduled workflow is code-ready but remains dormant until the secret is configured. No provider credentials are available to this development session.
