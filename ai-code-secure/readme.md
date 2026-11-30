With your wheel built in `dist/`, follow this quick-start guide to deploy **AI Code Secure** into any live **GitLab** or **GitHub** repository.

---

### 1. Install the Package

Install the built wheel into your local or CI runner environment:

```bash
pip install dist/ai_code_secure-0.1.0-py3-none-any.whl

```

---

### 2. Initialize Your Target Repository

Navigate to your Node.js repository, create a setup branch, and run `init` for your target platform:

```bash
cd /path/to/your-repo
git checkout -b chore/setup-ai-code-secure

# Choose one:
ai-code-secure init --platform gitlab
# OR
ai-code-secure init --platform github

```

Add the temporary runtime artifacts directory to your `.gitignore`:

```gitignore
.ai-code-secure/artifacts/

```

---

### Generate a Vulnerability Test Fixture

After installing the current package, run this from the target repository root:

```bash
ai-code-secure generate-test
# Or choose a new file:
ai-code-secure generate-test --output tests/fixtures/security-demo.js
```

If the launcher is unavailable, use `python -m ai_code_secure generate-test` with the same options.

The command creates a deliberately unsafe JavaScript fixture covering `CX-001`, `CX-002`, `CX-003`, `SQ-001`, and `SQ-002`, plus inventory logic flaws. The credential is fake. Existing files are never overwritten. Do not execute, import, or merge the fixture into production. To trigger the CI agent, commit and push it on a disposable feature branch; the context acquisition skill ignores uncommitted changes. Review and remove or remediate the fixture afterward.

To use this command from the current source checkout, install the package with `pip install -e ./ai-code-secure` from the workspace root, or rebuild the wheel before installing it.

---

### 3. Configure `ai-code-secure.yaml`

Update `ai-code-secure.yaml` in the root of your repository to match your project:

```yaml
project:
  name: "my-service"
  base_branch: "main"
  primary_language: "nodejs"
  test_command: "npm test"

vcs:
  provider: "gitlab" # or "github"
  host: "https://gitlab.com" # or "https://github.com"
  remediation_branch_prefix: "ai-remediation/"
  require_human_approval: true
  auto_merge_on_approval: false

security_rules:
  severity_threshold: "MEDIUM"

reporting:
  artifacts_dir: ".ai-code-secure/artifacts"
  impact_reports_dir: "docs/impact-reports"
  vulnerability_reports_dir: "docs/vulnerability_report"
  history_log: ".ai-code-secure/history.json"

```

---

### 4. Configure CI/CD & Secrets (Never Commit Tokens)

#### Option A: GitLab Setup

1. **Include Pipeline:** Add to `.gitlab-ci.yml`:
```yaml
include:
  - local: '.gitlab-ci.ai-secure.yml'

```


2. **Add Masked Variables:** Go to **Settings → CI/CD → Variables** and add:
* `GITLAB_TOKEN` (`api` + `write_repository` scopes, **Masked: Yes**, **Protected: No**)
* `LLM_API_KEY` (**Masked: Yes**)



#### Option B: GitHub Setup

1. **Enable PR Permissions:** Go to **Settings → Actions → General → Workflow permissions**, select **Read and write permissions**, and check **Allow GitHub Actions to create and approve pull requests**.
2. **Add Copilot CLI Token:** Create a fine-grained personal access token owned by your personal account, grant it the **Copilot Requests** account permission, and limit repository access to this repository. Add it under **Settings → Secrets and variables → Actions** as `COPILOT_GITHUB_TOKEN`. The workflow uses the built-in `GITHUB_TOKEN` for repository operations; do not use a classic personal access token.

*The GitHub workflow installs GitHub Copilot CLI on Node.js 22 and runs the configured orchestrator prompt. For GitLab, set `ACS_AGENT_RUNNER` to your enterprise AI agent CLI command.*

---

### 5. Merge & Verify

Commit and merge your setup branch into `main`:

```bash
git add .
git commit -m "chore: configure AI Code Secure pipeline"
git push -u origin chore/setup-ai-code-secure

```

Once merged, pushing to any feature branch triggers **pre-merge review & isolated remediation (`ai-remediation/*`)**, pauses for your **MR/PR approval**, and generates a **post-merge impact report** in `docs/impact-reports/`.

After vulnerability analysis, the pre-merge job commits a readable `vulnerability-<branch>-<short-sha>.md` to the triggering feature branch under `reporting.vulnerability_reports_dir` (default `docs/vulnerability_report/`). A copy named `vulnerability-report.md` is also included in CI artifacts. The report commit uses `[skip ci]` and is refused if the branch advanced since the scan or is a base/remediation branch. The GitHub workflow token needs contents-write permission; GitLab requires `GITLAB_TOKEN` with `write_repository` permission. Protected branches may prohibit bot pushes. Reports include security findings: review the generated descriptions and recommendations for sensitive information before making a repository public.

For more context on running AI-assisted security workflows inside private enterprise environments, see [How to Run AI in Secure Environments with GitLab Duo Self-Hosted](https://www.youtube.com/watch?v=u5PRHXkg16I).