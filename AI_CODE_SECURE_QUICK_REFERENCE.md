# AI Code Secure - Quick Reference Guide

## 🎯 At a Glance

**What**: Multi-agent AI security review & auto-remediation pipeline  
**When**: On every feature branch push  
**Where**: GitHub/GitLab CI/CD  
**Who**: Automated agents + human developer (approval gate)  
**Outcome**: Fixed vulnerabilities + impact documentation  

---

## 🔄 The 4-Agent Pipeline

```
┌────────────────────────────────────────────────────────────┐
│ ORCHESTRATOR: Decides what happens next                   │
└────────────────────┬───────────────────────────────────────┘
                     │
   ┌─────────────────┼─────────────────┐
   │                 │                 │
┌──▼────────┐  ┌──────▼────────┐  ┌───▼─────────┐
│  AGENT 1  │  │   AGENT 2     │  │  AGENT 3    │
│Context    │  │ Vulnerability │  │   Code      │
│Acq.       │  │    Review     │  │   Fixer     │
│           │  │               │  │             │
│Read Git   │  │ Run Rules +   │  │Create MR    │
│Changes    │  │AI Analysis    │  │Test Fixes   │
└──────┬────┘  └────┬──────────┘  └──────┬──────┘
       │             │                    │
       └─────────────┼────────────────────┘
                     │
              Needs Fixes?
                 YES  │  NO
                  │   │
            ┌─────▼┐ │
            │MR    │ │
            │Wait  │ │
            │      │ │
            └─────┬┘ │
                  │  │
            [Developer Approves & Merges]
                  │  │
                  ├──┤
                  │  │
            ┌─────▼──▼────────┐
            │   AGENT 4       │
            │Documentation    │
            │& Metrics        │
            └─────────────────┘
                   │
            Impact Report ✅
```

---

## 📋 Agent Roles Quick Reference

| Agent | Role | Input | Output | Key Action |
|-------|------|-------|--------|------------|
| **0** | Orchestrator | Config | Phase decision | Routes workflow |
| **1** | Context Acq. | Git repo | Context JSON | Maps changed files |
| **2** | Vuln Review | Context JSON | Vuln JSON | Finds security issues |
| **3** | Code Fixer | Vuln JSON | Remediation JSON | Fixes + Creates MR |
| **4** | Documentation | All JSONs | Impact Report | Tracks improvements |

---

## 🛡️ Security Rules Covered

### **Checkmarx-Style (CX-\*)**
- **CX-001**: Command/Code Injection (eval, exec)
- **CX-002**: Hardcoded Secrets (API keys, passwords)
- **CX-003**: Cross-Site Scripting (innerHTML, dangerous DOM)
- **CX-004**: SQL Injection (string concat in queries)

### **SonarQube-Style (SQ-\*)**
- **SQ-001**: Empty Catch Blocks (silent failures)
- **SQ-002**: Weak Cryptography (MD5, SHA1, Math.random)
- **SQ-003**: OWASP Top 10 violations

---

## 📊 Severity Levels

```
🔴 CRITICAL  → Immediate exploitation risk (requires fix)
🟠 HIGH      → Exploitable under conditions (should fix)
🟡 MEDIUM    → Potential risk (consider fixing)
🔵 LOW       → Code quality/defense-in-depth (optional)
```

**Threshold Gate**: Configure minimum severity to trigger auto-remediation

---

## 🚀 How to Trigger

### **Option A: GitHub**
```bash
git commit -am "feat: add user auth"
git push origin feature/user-auth
# → GitHub Actions workflow runs automatically
```

### **Option B: GitLab**
```bash
git commit -am "feat: add user auth"
git push origin feature/user-auth
# → GitLab CI pipeline runs automatically
```

---

## 🔍 What Happens: Pre-Merge Phase

```
1. Push feature branch
   ↓
2. Agent 1: Extract diffs (read-only)
   • List changed files
   • Map to test suites
   • Analyze code intent
   ↓
3. Agent 2: Security review (read-only)
   • Run static rules
   • AI semantic analysis
   • Decide if fixes needed
   ↓
   NO FIXES → Go to Post-Merge (clean commit)
   FIXES NEEDED ↓
4. Agent 3: Create fixes (isolated branch)
   • Create: ai-remediation/feature-abc123
   • Apply: Security fixes
   • Run: npm test
   • Push: Remediation branch
   • Create: Merge Request to feature branch
   ↓
5. 🛑 WAIT: Developer reviews MR
   • Developer inspects fixes
   • Approves or rejects
   • Merges into feature branch
   ↓
6. Post-Merge Phase Triggered
```

---

## 📝 What Happens: Post-Merge Phase

```
1. Developer merges remediation MR
   ↓
2. Workflow triggered (detected via MR merge)
   ↓
3. Agent 4: Generate impact report
   • Load all artifacts
   • Synthesize before/after
   • Update history metrics
   • Generate markdown report
   ↓
4. Commit impact report to feature branch
   • File: docs/impact-reports/impact-feature-*.md
   • Marked: [skip ci] (no re-trigger)
   ↓
5. ✅ Feature branch now ready to merge to main
```

---

## 📂 Directory Structure

```
repository/
├── .ai-code-secure/
│   ├── artifacts/              (Generated during run)
│   │   ├── context-report.json
│   │   ├── vulnerability-report.json
│   │   ├── vulnerability-report.md
│   │   └── remediation-report.json
│   ├── history.json            (Updated after each merge)
│   ├── skills/
│   │   ├── context-acquisition/SKILL.md
│   │   ├── vulnerability-review/SKILL.md
│   │   ├── code-fixer/SKILL.md
│   │   └── documentation/SKILL.md
│   └── agents/
│       ├── orchestrator.agent.md
│       ├── context-acquisition.agent.md
│       ├── vulnerability-review.agent.md
│       ├── code-fixer.agent.md
│       └── documentation.agent.md
├── docs/
│   ├── vulnerability_report/   (Pre-merge reports)
│   │   └── vulnerability-feature-*.md
│   └── impact-reports/         (Post-merge reports)
│       └── impact-feature-*.md
├── ai-code-secure.yaml         (Pipeline config)
├── .github/workflows/           (GitHub)
│   └── ai-code-secure.yml
└── .gitlab-ci.yml              (GitLab, includes below)
    └── includes .ai-code-secure.yml
```

---

## ⚙️ Configuration Essentials

**File**: `ai-code-secure.yaml`

```yaml
project:
  name: "my-service"           # Service name
  base_branch: "main"          # Protected branch
  primary_language: "nodejs"   # nodejs | java
  test_command: "npm test"     # Your test runner

security_rules:
  severity_threshold: "MEDIUM" # Min severity to trigger fixes
  # CRITICAL = only critical
  # HIGH = critical + high
  # MEDIUM = critical + high + medium
  # LOW = all issues

vcs:
  provider: "github"           # github | gitlab
  require_human_approval: true # Must review before merge
```

---

## 🔐 Secrets & Env Vars

### **GitHub**
Add to: **Settings → Secrets and variables → Actions**

```
COPILOT_GITHUB_TOKEN    # Copilot CLI auth
LLM_API_KEY             # AI model API key
```

### **GitLab**
Add to: **Settings → CI/CD → Variables**

```
GITLAB_TOKEN            # Repository access
LLM_API_KEY             # AI model API key
```

---

## ✅ Safety Guarantees

| Guarantee | Mechanism | Why |
|-----------|-----------|-----|
| No auto-merge | Human approval gate | Developers retain control |
| No main branch edits | Branch protection | Prevents production impact |
| No test failures | Pre-push test run | Ensures quality |
| No lost changes | Isolated remediation branch | Feature branch untouched |
| No infinite loops | Remediation branch skip | Pipeline guard rails |

---

## 📊 Output Files

### **Pre-Merge** (Before approval)
```
docs/vulnerability_report/
└── vulnerability-feature-abc123.md   # Human-readable findings

.ai-code-secure/artifacts/
├── context-report.json               # Code diff analysis
├── vulnerability-report.json         # Structured findings
└── remediation-report.json           # Applied fixes + MR link
```

### **Post-Merge** (After approval)
```
docs/impact-reports/
└── impact-feature-20241130.md       # Impact summary + metrics

.ai-code-secure/
└── history.json                      # Cumulative trends
```

---

## 🔧 Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Workflow doesn't trigger | Running on main/remediation branch | Push to feature branch |
| Agent 3 creates no MR | No vulnerabilities found | Check Agent 2 output |
| Tests fail in Agent 3 | Broken fixes | Review `remediation-report.json` |
| Impact report missing | MR not merged | Ensure MR is merged, not closed |
| "Agent X: missing artifact" | Upstream agent failed | Check Agent X-1 logs |

---

## 📈 Monitoring

**What to track**:
- Number of vulnerabilities found per week
- Fix rate (% of findings fixed)
- Time to approve & merge remediation MRs
- Test pass rate on fixes
- Severity trend (improving/degrading)

**Where to find**:
- `.ai-code-secure/history.json` → Cumulative metrics
- `docs/impact-reports/*.md` → Per-merge details
- CI/CD logs → Full execution trace

---

## 🎯 Best Practices

✅ **DO**:
- Review remediation MR thoroughly before approving
- Adjust `severity_threshold` based on your risk tolerance
- Regularly review `history.json` for trends
- Keep test suite healthy (Agent 3 depends on it)
- Commit configuration (`ai-code-secure.yaml`) to version control

❌ **DON'T**:
- Force-push feature branch during review (invalidates artifacts)
- Manually edit `remediation-report.json` (triggers re-runs)
- Merge directly to main (bypass the security pipeline)
- Disable human approval gate for speed
- Commit secrets (use environment variables)

---

## 📞 Quick Links

**AI Code Secure Documentation**: `.ai-code-secure/readme.md`  
**Agent Implementations**: `.ai-code-secure/agents/*.agent.md`  
**Skill Details**: `.ai-code-secure/skills/*/SKILL.md`  
**Configuration Template**: `ai-code-secure.yaml`  
**CI Workflows**: `.github/workflows/ai-code-secure.yml`

---

## 🚦 Workflow State Machine

```
START
  ↓
Push feature branch?
  ├─ YES → Run Agent 1-2 (Pre-Merge)
  │         ↓
  │      Vulnerabilities found?
  │         ├─ YES → Run Agent 3 (Create MR)
  │         │         ↓
  │         │      🛑 Wait for approval
  │         │         ↓
  │         │      Developer merges MR?
  │         │         ├─ YES → Run Agent 4 (Post-Merge)
  │         │         │         ↓
  │         │         │      ✅ Feature ready for main
  │         │         │
  │         │         └─ NO → Closed/rejected
  │         │                  (feature unchanged)
  │         │
  │         └─ NO → Clean commit
  │                  (run Agent 4 for baseline)
  │
  └─ NO → Loop
```

---

## 🎓 Learning Path

1. **Understand Config**: Read `ai-code-secure.yaml` comments
2. **Review Examples**: Check sample reports in `docs/`
3. **Run Test Flow**: Push vulnerability fixture, observe full workflow
4. **Inspect Artifacts**: Review JSON files in `.ai-code-secure/artifacts/`
5. **Customize Rules**: Modify rule thresholds in config
6. **Monitor Trends**: Track improvements in `history.json`

