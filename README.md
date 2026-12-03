# Repo360 ChatOps (AI SDLC)

Trigger [Repo360](https://github.com/Adithya-Meda/repo360) audits directly from GitHub Issues using slash commands and summarize findings with **GitHub Copilot credits** (no external AI API key required).

Packaged as a **self-contained Composite Action (`action.yml`)** with the full `repo360` codebase included — no external action dependencies, and any client repo only needs one short workflow YAML file.

## Client Setup (1 File, Zero Scripts)

1. **Repository (or Organization) Settings -> Secrets and variables -> Actions:**
   - Variable `REPO360_APP_ID`: Numeric GitHub App ID
   - Secret `REPO360_APP_PRIVATE_KEY`: GitHub App `.pem` private key
   - Variable `REPO360_ORG` *(optional)*: Default comma-separated orgs
   - Variable `COPILOT_MODEL` *(optional)*: Copilot model ID (uses Copilot default if omitted)
2. **Add `.github/workflows/repo360-chatops.yml` to the client repo:**
   ```yaml
   name: "Repo360 ChatOps"

   on:
     issue_comment:
       types: [created]

   permissions:
     contents: read
     issues: write
     copilot-requests: write

   jobs:
     chatops:
       if: >-
         !github.event.issue.pull_request &&
         contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'), github.event.comment.author_association)
       runs-on: ubuntu-latest
       timeout-minutes: 30
       steps:
         - uses: Adithya-Meda/repo360-chatops@v1.0.0 # Or pin to a specific commit SHA
           with:
             app_id: ${{ vars.REPO360_APP_ID }}
             private_key: ${{ secrets.REPO360_APP_PRIVATE_KEY }}
   ```
   *(Note: `Adithya-Meda/repo360-chatops` must be `public` — or `internal` within a GitHub Enterprise — for external client repos to reference it via `uses:`.)*
3. **Organization Policy:** GitHub Copilot CLI/SDK usage in Actions is required (`GITHUB_TOKEN` with `copilot-requests: write`); AI summarization is the sole mode and fails the job if Copilot is unavailable.

## Supported Slash Commands

Comment on any Issue:
- `/audit` — Governance, security, and CI/CD compliance audit
- `/finops` — Storage quotas, Actions artifacts, and package registry profiling
- `/dora` — Deployment Frequency, Lead Time, Change Failure Rate, and MTTR
- `/runners` — Self-hosted Actions runner fleet analytics
- `/activity` — Contributor activity and engagement metrics
- `/bypass` — Push-protection and ruleset bypass ledger
- `/all` — Run all 6 Repo360 modules

Optional org filter: `/finops --org OrgAlpha,OrgBeta`
