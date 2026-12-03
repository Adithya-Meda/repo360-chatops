# Repo360 ChatOps (AI SDLC)

Trigger [Repo360](https://github.com/Adithya-Meda/repo360) audits directly from GitHub Issues using slash commands and summarize findings with **GitHub Copilot credits** (no external AI API key required).

## Supported Slash Commands

Comment on any Issue in this repository:
- `/audit` — Governance, security, and CI/CD compliance audit
- `/finops` — Storage quotas, Actions artifacts, and package registry profiling
- `/dora` — Deployment Frequency, Lead Time, Change Failure Rate, and MTTR
- `/runners` — Self-hosted Actions runner fleet analytics
- `/activity` — Contributor activity and engagement metrics
- `/bypass` — Push-protection and ruleset bypass ledger
- `/all` — Run all 6 Repo360 modules

Optional org filter: `/finops --org OrgAlpha,OrgBeta`

## Setup

1. **Repository Settings -> Secrets and variables -> Actions:**
   - Variable `REPO360_APP_ID`: Numeric GitHub App ID
   - Secret `REPO360_APP_PRIVATE_KEY`: GitHub App `.pem` private key
   - Variable `REPO360_ORG` *(optional)*: Default comma-separated orgs
   - Variable `COPILOT_MODEL` *(optional)*: Copilot model ID (default: `claude-sonnet-4.5`)
2. **Organization Policy:** GitHub Copilot CLI/SDK usage in Actions is required (`GITHUB_TOKEN` with `copilot-requests: write`); AI summarization is the sole mode and fails the job if Copilot is unavailable.
3. **Authorization:** Only `OWNER`, `MEMBER`, and `COLLABORATOR` issue comments can trigger workflows.

## Output Delivery

Because GitHub's Issues API does not support direct binary `.xlsx` attachments in comments, the workflow:
1. Uploads the generated `.xlsx` workbook(s) as a workflow artifact (`60`-day retention).
2. Comments back on the Issue with a Copilot-generated executive summary and the direct artifact/run link.
