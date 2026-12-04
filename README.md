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
       runs-on: ubuntu-latest
       steps:
         - uses: Adithya-Meda/repo360-chatops@v1.0.0 # Or pin to a specific commit SHA
           with:
             app_id: ${{ vars.REPO360_APP_ID }}
             private_key: ${{ secrets.REPO360_APP_PRIVATE_KEY }}
   ```
   *(Note: `Adithya-Meda/repo360-chatops` is `public` so external client repos can reference it via `uses:`.)*
3. **Organization Policy:** GitHub Copilot CLI/SDK usage in Actions is required (`GITHUB_TOKEN` with `copilot-requests: write`); AI summarization is the sole mode and fails the job if Copilot is unavailable.

## Action Inputs (`with:`)

| Input | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `app_id` | Yes | — | GitHub App numeric ID |
| `private_key` | Yes | — | GitHub App RSA private key (`.pem` string) |
| `github_token` | No | `${{ github.token }}` | Token with `issues: write` and `copilot-requests: write` |
| `org` | No | `""` *(all installed orgs)* | Comma-separated organizations to audit |
| `copilot_model` | No | `""` *(Copilot default)* | Optional GitHub Copilot model ID |
| `output_dir` | No | `"./repo360-output"` | Directory to store generated `.xlsx` workbooks |
| `retention_days` | No | `"60"` | Artifact retention period in days (`1`–`90`) |

## Supported Slash Commands

Comment on any Issue:
- `/audit` — Governance, security, and CI/CD compliance audit
- `/finops` — Storage quotas, Actions artifacts, and package registry profiling
- `/dora` — Deployment Frequency, Lead Time, Change Failure Rate, and MTTR
- `/runners` — Self-hosted Actions runner fleet analytics
- `/activity` — Contributor activity and engagement metrics
- `/bypass` — Push-protection and ruleset bypass ledger
- `/all` — Run all 6 Repo360 modules
- `/proceed` — Open human-reviewed remediation Pull Requests (requires `Contents: write` and `Pull requests: write`; workflow fixes also require `Workflows: write`):
  - **Repo files:** `codeowners`, `dependabot`, `copilot_instructions`, `pull_request_template`, `issue_template`, `devcontainer`, `pre_commit`
  - **Workflow files:** `sha_pinning`, `concurrency`, `workflow_retention`
  - Example: `/proceed add codeowners for my-repo with * @owner, /scripts/ @team`

Optional org filter: `/finops --org OrgAlpha,OrgBeta`
