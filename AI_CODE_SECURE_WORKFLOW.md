# AI Code Secure - Complete Workflow Analysis

## 🎯 Overview

**AI Code Secure** is a multi-agent AI-powered security review and remediation pipeline that:
1. **Analyzes** code changes for security vulnerabilities and quality issues
2. **Remediates** vulnerabilities in isolated branches with human approval
3. **Documents** post-merge impact and maintains historical metrics

**Technology Stack:**
- **Framework**: Multi-agent orchestration with AI agents (Agents 1-4)
- **VCS Platforms**: GitHub & GitLab (with CI/CD integration)
- **Analysis**: SonarQube/Checkmarx-inspired static rules + AI semantic analysis
- **Outputs**: JSON artifacts + Markdown reports + Impact documentation

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Master Orchestrator (Agent 0)                │
│                      Pipeline Coordinator                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                 ┌─────────┴─────────┐
                 │                   │
        ┌────────▼─────────┐    ┌────▼──────────────┐
        │   PRE-MERGE      │    │   POST-MERGE      │
        │   (Phase 1)      │    │   (Phase 2)       │
        └────────┬─────────┘    └────┬──────────────┘
                 │                   │
        ┌────────┴───────────────┐   │
        │                        │   │
   ┌────▼──────┐  ┌────────┐    │   │
   │ Agent 1   │  │ Agent 2│    │   │
   │ Context   │  │Vuln    │    │   │
   │ Acq.      │  │Review  │    │   │
   └────┬──────┘  └────┬───┘    │   │
        │              │        │   │
   Context-     Vulnerability  │   │
   Report.json  Report.json    │   │
        │              │        │   │
        │         ┌────▼────┐   │   │
        │         │Decision │   │   │
        │         │Gate     │   │   │
        │         └────┬────┘   │   │
        │              │        │   │
        │    ┌─────────┴────┐   │   │
        │    │              │   │   │
   Fixes ┌───▼────┐    ┌────▼──┐   │
   Need? │ Agent 3│    │Agent 4│   │
        │ Code   │    │  Docs │   │
        │ Fixer  │    │       │   │
        └────┬───┘    └───┬────┘   │
             │            │        │
        Remediation   Impact       │
        Report.json   Report      │
             │            │        │
        GitLab MR    Feature      │
        (approval)   Branch       │
             │            │        │
             └────┬────────┘       │
                  │ (merge)        │
                  │                │
                  └────────┬───────┘
                           │
                    ✅ Feature Ready
```

---

## 📊 Multi-Agent Architecture

### **Agent 0: Orchestrator** (Coordinator)
**Role**: Pipeline governance & state machine orchestration

**Responsibilities**:
- Load `ai-code-secure.yaml` configuration
- Branch protection checks (never run on base/remediation branches)
- Invoke agents in correct sequence (1 → 2 → 3/4)
- Enforce mandatory human approval gate
- Manage phase transitions (pre-merge ↔ post-merge)

**Key Invariants**:
- ❌ Never modifies code directly
- ❌ Never merges MRs automatically
- ✅ Halts at approval gate for human review
- ✅ Respects base branch protection

---

### **Agent 1: Context Acquisition** (Read-Only)
**Role**: Git diff extraction & architectural analysis

**Input**: Git repository state (committed changes only)

**Output**: `.ai-code-secure/artifacts/context-report.json`

**Key Steps**:
1. Load `ai-code-secure.yaml` (project stack, test framework)
2. Extract committed diffs: `git diff base_branch...HEAD`
3. Detect stack:
   - **Node.js/TypeScript**: Check `package.json`, find Jest/Mocha tests
   - **Java**: Check `pom.xml`/`build.gradle`, find JUnit tests
4. Map changed files to test suites
5. Analyze code intent (feature/bugfix/refactor/config/test)
6. Identify risk surfaces (user_input, database_query, external_call, etc.)

**Output Schema**:
```json
{
  "metadata": {
    "feature_branch": "feature/user-auth",
    "base_branch": "main",
    "commit_sha": "abc123def456",
    "project_stack": "nodejs",
    "test_framework": "jest"
  },
  "summary": "Adds user authentication endpoint with password hashing",
  "changed_files": [
    {
      "path": "src/api/auth.js",
      "status": "M",
      "language": "javascript",
      "change_type": "feature",
      "logic_summary": "POST /auth/login validates credentials and returns JWT",
      "risk_surfaces": ["user_input", "database_query", "cryptography"],
      "related_tests": ["tests/api/auth.test.js"],
      "diff": "...<unified diff>"
    }
  ]
}
```

**Guardrails**:
- 🔒 Strictly read-only (no commits/pushes)
- 📌 Analyze only committed changes
- ⏭️ Skip lockfiles, build outputs, .ai-code-secure artifacts

---

### **Agent 2: Vulnerability & Quality Review** (Read-Only)
**Role**: Static security analysis + AI semantic review

**Input**: 
- `.ai-code-secure/artifacts/context-report.json` (from Agent 1)
- Project files (read-only)
- `ai-code-secure.yaml` (severity threshold)

**Output**: `.ai-code-secure/artifacts/vulnerability-report.json`

**Analysis Layers**:

#### Layer 1: Deterministic Static Rules
Runs bundled rule scanner (`static_rule_scanner.py`):
- **CX-001**: Command/Code Injection (eval, exec, spawn)
- **CX-002**: Hardcoded Secrets (API keys, passwords)
- **CX-003**: Cross-Site Scripting (innerHTML, dangerouslySetInnerHTML)
- **CX-004**: SQL Injection (string concatenation in queries)
- **SQ-001**: Empty Catch Blocks (silent failures)
- **SQ-002**: Weak Cryptography (MD5, SHA1, Math.random)
- **SQ-003**: OWASP Top 10 patterns

#### Layer 2: AI Semantic Analysis
- Context-aware security reasoning
- Data flow analysis
- Configuration security patterns
- API security best practices

**Severity Levels**:
- 🔴 **CRITICAL**: Immediate exploitation risk (RCE, auth bypass)
- 🟠 **HIGH**: Exploitable under specific conditions (SQLi, XSS)
- 🟡 **MEDIUM**: Potential security risk (weak crypto, missing validation)
- 🔵 **LOW**: Code quality or defense-in-depth issue

**Threshold Gate** (`security_rules.severity_threshold`):
- If `threshold == "CRITICAL"`: Only CRITICAL findings trigger remediation
- If `threshold == "MEDIUM"`: CRITICAL + HIGH + MEDIUM findings trigger remediation

**Output Schema**:
```json
{
  "metadata": {
    "review_timestamp": "2024-11-30T10:50:39Z",
    "severity_threshold": "MEDIUM",
    "findings_count": 2,
    "remediation_required": true
  },
  "findings": [
    {
      "id": "CX-002-1",
      "rule_id": "CX-002",
      "rule_name": "Hardcoded Secrets",
      "severity": "CRITICAL",
      "file_path": "src/config.js",
      "line_number": 5,
      "snippet": "const API_KEY = 'sk_live_12345...'",
      "description": "API key hardcoded in source",
      "remediation_plan": "Move to environment variable process.env.API_KEY"
    }
  ],
  "summary": "2 critical findings detected. Remediation required.",
  "remediation_required": true
}
```

**Guardrails**:
- 🔒 Read-only analysis
- 📋 Every finding must cite rule ID, file, line, snippet, remediation
- 🎯 Apply configured severity threshold
- ✅ Output even for clean commits (empty findings array)

---

### **Agent 3: Code Fixer & MR Creator** (Isolated Branch Write)
**Role**: Apply fixes, test, create merge request for approval

**Input**:
- `.ai-code-secure/artifacts/context-report.json`
- `.ai-code-secure/artifacts/vulnerability-report.json`
- Project source code (editable)

**Output**: 
- Isolated remediation branch (`ai-remediation/<feature>-<sha>`)
- GitLab/GitHub Merge Request (not auto-merged)
- `.ai-code-secure/artifacts/remediation-report.json`

**Execution Workflow**:

1. **Gate Check**:
   - If `vulnerability-report.json.remediation_required == false` → skip to Agent 4
   - Otherwise → proceed with remediation

2. **Create Isolated Branch**:
   ```bash
   git checkout -b ai-remediation/feature-abc123def
   ```
   - ✅ Isolated, non-destructive
   - ✅ Never commits to feature/main branches directly
   - ✅ Derives from current feature branch

3. **Apply Targeted Fixes** (per finding):
   
   **CX-001 (Injection)**:
   ```javascript
   // Before
   function run(code) { return eval(code); }
   
   // After
   function run(code) { return JSON.parse(code); }
   ```
   
   **CX-002 (Hardcoded Secrets)**:
   ```javascript
   // Before
   const API_KEY = 'sk_live_12345...';
   
   // After
   const API_KEY = process.env.API_KEY;
   ```
   
   **CX-003 (XSS)**:
   ```javascript
   // Before
   div.innerHTML = userInput;
   
   // After
   div.textContent = userInput; // or use DOMPurify
   ```
   
   **SQ-001 (Empty Catch)**:
   ```javascript
   // Before
   try { risky(); } catch(e) { }
   
   // After
   try { risky(); } catch(e) { console.error('Failed:', e); }
   ```
   
   **SQ-002 (Weak Crypto)**:
   ```javascript
   // Before
   crypto.createHash('md5').update(password).digest('hex');
   
   // After
   crypto.createHash('sha256').update(password).digest('hex');
   ```

4. **Run Test Suite**:
   ```bash
   npm test  # (or project.test_command)
   ```
   - ✅ Ensures fixes don't break existing functionality
   - ✅ Max 2 self-correction attempts if tests fail
   - ⚠️ Pushes with `Draft:` prefix if tests still fail

5. **Commit to Remediation Branch**:
   ```bash
   git commit -m "fix(security): remediate reported findings"
   git push origin ai-remediation/feature-abc123def
   ```

6. **Create Merge Request** (GitHub/GitLab):
   - **Source**: `ai-remediation/feature-abc123def`
   - **Target**: Original feature branch (e.g., `feature/user-auth`)
   - **Status**: `AWAITING_APPROVAL` (developer must review & approve)
   - **Description**: Lists all fixes applied, test results

**Output Schema**:
```json
{
  "remediation_branch": "ai-remediation/feature-abc123def",
  "feature_branch": "feature/user-auth",
  "base_branch": "main",
  "status": "AWAITING_APPROVAL",
  "test_command": "npm test",
  "test_result": "PASSED",
  "merge_request": {
    "iid": 42,
    "url": "https://github.com/owner/repo/pull/42",
    "title": "fix(security): remediate reported findings",
    "source_branch": "ai-remediation/feature-abc123def",
    "target_branch": "feature/user-auth"
  },
  "fixes": [
    {
      "rule_id": "CX-002",
      "file_path": "src/config.js",
      "line_number": 5,
      "before_snippet": "const API_KEY = 'sk_live_12345...'",
      "after_snippet": "const API_KEY = process.env.API_KEY"
    }
  ]
}
```

**Guardrails**:
- 🔒 Isolated branch only (never direct to feature/main)
- ⛔ Never auto-merge (requires human approval)
- 🧪 Test before pushing
- 📝 Exact before/after snippets in report
- ⏱️ Max 2 self-correction attempts

---

### **Agent 4: Post-Merge Documentation** (Docs Write)
**Role**: Synthesize impact report & update historical metrics

**Trigger**: After developer approves & merges remediation MR into feature branch

**Input**:
- `.ai-code-secure/artifacts/context-report.json`
- `.ai-code-secure/artifacts/vulnerability-report.json`
- `.ai-code-secure/artifacts/remediation-report.json`
- `.ai-code-secure/history.json` (previous metrics)

**Output**:
- `docs/impact-reports/impact-<branch>-<timestamp>.md` (Markdown report)
- `.ai-code-secure/history.json` (updated metrics)

**Report Content**:
```markdown
# Security Impact Report

**Branch**: feature/user-auth  
**Commit**: abc123def456  
**Date**: 2024-11-30  

## Summary
Fixed 2 critical vulnerabilities in authentication module. Zero test failures.

## Findings Fixed
- **CX-002**: Moved API key to environment variable
- **SQ-002**: Upgraded MD5 → SHA256 for password hashing

## Before-After Metrics
| Metric | Before | After |
|--------|--------|-------|
| Critical Issues | 2 | 0 |
| Security Debt | High | Low |
| Test Coverage | 85% | 85% |
| Build Status | ✅ | ✅ |

## Historical Context
*Third remediation this quarter. Total fixes: 7 (all merged)*

## Recommendations
- Review other password hashing occurrences
- Audit all hardcoded configuration
```

**Metrics Tracked** (`history.json`):
- Total vulnerabilities fixed
- Trend analysis (improving/degrading)
- By severity (CRITICAL, HIGH, MEDIUM, LOW)
- By category (CX-*, SQ-*)
- Merge rate & approval times
- Developer patterns

**Guardrails**:
- ✅ Trigger only after MR merge (not on close/reject)
- 📝 Scoped writes (docs/ + history.json only)
- 🔒 Never modifies application code
- 📊 Historical continuity with prior reports

---

## 🔄 Complete Workflow Timeline

### **Phase 1: Pre-Merge (Triggered on Feature Branch Push)**

```
Developer pushes feature branch
         ↓
GitHub/GitLab workflow triggered
         ↓
Orchestrator checks: branch != main && branch !~ /ai-remediation/
         ↓
Agent 1: Extract diffs, map tests
         ↓
context-report.json ✅
         ↓
Agent 2: Run static rules + AI analysis
         ↓
vulnerability-report.json ✅
         ↓
         ├─→ Remediation required? NO
         │        ↓
         │   Agent 4: Document clean commit
         │        ↓
         │   Impact report (baseline)
         │        ↓
         │   ✅ Feature branch clean
         │
         └─→ Remediation required? YES
                  ↓
           Agent 3: Create isolated branch
                  ↓
           Apply fixes → Run tests
                  ↓
           Tests pass? ✅ → Push remediation branch
                  ↓
           Create MR to feature branch
                  ↓
           remediation-report.json ✅
                  ↓
           🛑 HALT: Waiting for Developer Approval
                  ↓
           [Developer reviews MR → Approves → Merges]
```

### **Phase 2: Post-Merge (Triggered after MR Merge)**

```
Developer merges ai-remediation/* into feature branch
         ↓
GitHub/GitLab workflow triggered
         ↓
Orchestrator checks: MR.head == ai-remediation/* && MR.merged == true
         ↓
Agent 4: Load all artifacts + history
         ↓
Generate impact report
         ↓
Update history.json
         ↓
Commit impact report to feature branch with [skip ci]
         ↓
✅ Feature branch ready for merge to main
```

---

## 🛡️ Safety Mechanisms

### **Branch Protection**
- ✅ Never runs on base branch (`main`/`master`)
- ✅ Never runs on remediation branches (`ai-remediation/*`)
- ✅ Prevents infinite loop of remediation branches

### **Isolation**
- ✅ Fixes applied only to dedicated remediation branch
- ✅ Feature branch untouched until developer approves
- ✅ No automatic merges to main/feature branches

### **Human-in-the-Loop**
- ✅ Developer must review & approve remediation MR
- ✅ Developer can reject fixes and retry
- ✅ Agent 4 only runs after confirmed merge

### **Test Verification**
- ✅ All fixes validated with project test suite
- ✅ Max 2 self-correction attempts
- ✅ Broken fixes marked as `TESTS_FAILED`

### **Artifact Validation**
- ✅ Each agent verifies upstream artifact before proceeding
- ✅ Malformed JSON halts pipeline
- ✅ Missing artifacts block downstream agents

---

## ⚙️ Configuration (`ai-code-secure.yaml`)

```yaml
project:
  name: "inventory-management"
  base_branch: "main"
  primary_language: "nodejs"  # nodejs | java
  test_command: "npm test"

vcs:
  provider: "github"  # github | gitlab
  host: "https://github.com"
  remediation_branch_prefix: "ai-remediation/"
  require_human_approval: true
  auto_merge_on_approval: false

security_rules:
  severity_threshold: "MEDIUM"  # CRITICAL | HIGH | MEDIUM | LOW
  ruleset: "sonarqube-checkmarx-hybrid"

reporting:
  artifacts_dir: ".ai-code-secure/artifacts"
  impact_reports_dir: "docs/impact-reports"
  vulnerability_reports_dir: "docs/vulnerability_report"
  history_log: ".ai-code-secure/history.json"
```

**Key Settings**:
- **severity_threshold**: Minimum severity to trigger remediation
- **auto_merge_on_approval**: If true, MR auto-merges after developer approval
- **remediation_branch_prefix**: Custom prefix for isolation branches
- **test_command**: Project-specific test runner

---

## 📁 Artifact Files Generated

| File | Agent | Phase | Purpose |
|------|-------|-------|---------|
| `.ai-code-secure/artifacts/context-report.json` | 1 | Pre | Code diff + test mapping |
| `.ai-code-secure/artifacts/vulnerability-report.json` | 2 | Pre | Security findings |
| `.ai-code-secure/artifacts/vulnerability-report.md` | 2 | Pre | Human-readable report |
| `.ai-code-secure/artifacts/remediation-report.json` | 3 | Pre | Applied fixes + MR link |
| `docs/impact-reports/impact-*.md` | 4 | Post | Impact analysis + metrics |
| `.ai-code-secure/history.json` | 4 | Post | Historical trends |

---

## 🔌 CI/CD Integration

### **GitHub Workflow** (`github-ai-secure.yml`)
- **Trigger**: Push to feature branch OR Pull Request closed + merged
- **Pre-Merge Job**: Runs Agents 1-3, uploads artifacts
- **Post-Merge Job**: Triggered when `ai-remediation/*` PR merged, runs Agent 4

### **GitLab Pipeline** (`.gitlab-ci.ai-secure.yml`)
- **Stage 1** (`ai_security_review`): Agents 1-3 on feature branches
- **Stage 2** (`ai_post_merge_docs`): Agent 4 after MR merge detected

---

## 📊 Outputs & Reporting

### **Pre-Merge Report Example**
```markdown
# Vulnerability Report

**Branch**: feature/user-auth  
**Commit**: abc123def456  
**Severity Threshold**: MEDIUM  

## Findings Summary
- 🔴 2 CRITICAL
- 🟠 1 HIGH
- 🟡 0 MEDIUM

## Remediation Required: YES

### Finding 1: Hardcoded API Key
- **Rule**: CX-002
- **Severity**: CRITICAL
- **File**: `src/config.js:5`
- **Issue**: API key hardcoded in source
- **Remediation**: Move to `process.env.API_KEY`

[... more findings ...]
```

### **Post-Merge Impact Report Example**
```markdown
# Security Impact Report

**Feature Branch**: feature/user-auth  
**Merge Date**: 2024-11-30  

## Metrics
| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Critical Issues | 3 | 0 | -100% |
| High Issues | 2 | 0 | -100% |
| Test Pass Rate | 100% | 100% | — |

## Changes Applied
- Moved 3 hardcoded API keys to environment variables
- Upgraded password hashing: MD5 → SHA256

## Historical Context
Cumulative fixes this quarter: 15 (all merged successfully)

## Recommendations
- Audit remaining hardcoded configuration
- Review API key rotation policy
```

---

## 🎓 Key Design Principles

1. **Safety First**: Human approval gate, isolated branches, test verification
2. **Deterministic**: Repeatable static rules + configuration-driven decisions
3. **Transparent**: Every decision logged, every finding explained
4. **Non-Invasive**: Read-only analysis, isolated fixes, feature branch untouched
5. **Scalable**: Multi-language support, extensible rule engine
6. **Developer-Centric**: Clear reporting, actionable remediation, no surprise merges

---

## 🚀 Next Steps

1. Install `ai-code-secure` package into repository
2. Run `ai-code-secure init --platform github`
3. Configure `ai-code-secure.yaml` for your project
4. Create feature branch with intentional vulnerabilities
5. Push and observe full workflow execution
6. Review remediation MR, approve, and merge
7. Verify post-merge impact report generated

