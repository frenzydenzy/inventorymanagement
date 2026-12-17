# AI Code Secure - State Machine & Process Flows

## 🔄 Complete State Machine Diagram

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          ORCHESTRATOR ENTRY POINT                         │
│                      (Triggered by CI/CD on branch push)                  │
└────────────────────────────┬─────────────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Load Config    │
                    │  & Verify Git   │
                    │  State          │
                    └────────┬────────┘
                             │
        ┌────────────────────┴────────────────────┐
        │                                         │
        │  Is branch == base_branch?             │
        │  (main/master)                         │
        │                                         │
     ┌──▼──┐                                  ┌──▼──┐
     │ YES │                                  │ NO  │
     └──┬──┘                                  └──┬──┘
        │                                        │
        │ EXIT (0)                              │
        │ Pipeline skips                        │  Is branch == ai-remediation/*?
        │ (base branch protected)                │
        │                                        │
        │                                     ┌──▼──┐
        │                                     │ YES │
        │                                     └──┬──┘
        │                                        │
        │                                        │ EXIT (0)
        │                                        │ Pipeline skips
        │                                        │ (remediation branch guard)
        │                                        │
        └────────────────────┬───────────────────┘
                             │
                    ┌────────▼────────┐
                    │  PHASE == ?      │
                    │                  │
         ┌──────────┴──────────┐
         │                     │
      ┌──▼─┐              ┌────▼───┐
      │PRE │              │ POST   │
      │    │              │        │
      └──┬─┘              └────┬───┘
         │                     │
         │                     │
╔════════╩═════════════════════╩════════════════════════════════════════════╗
║                           PHASE: PRE-MERGE                                ║
║                     (Triggered on feature branch push)                    ║
╚════════╦═════════════════════════════════════════════════════════════════╝
         │
    ┌────▼──────────────────┐
    │  AGENT 1              │
    │  Context Acquisition  │
    │                       │
    │  • Extract git diffs  │
    │  • Map test suites    │
    │  • Analyze logic      │
    └────┬──────────────────┘
         │
    ┌────▼────────────────────────────┐
    │  context-report.json exists?    │
    └────┬────────────────────┬───────┘
         │ NO                 │ YES
      FAIL │                  │
         │                    │
         │            ┌───────▼─────────────────┐
         │            │  AGENT 2                │
         │            │  Vulnerability Review   │
         │            │                         │
         │            │  • Run static rules     │
         │            │  • AI semantic analysis │
         │            │  • Apply severity gate  │
         │            └───────┬─────────────────┘
         │                    │
         │            ┌───────▼──────────────────────┐
         │            │  vulnerability-report.json  │
         │            │  exists & valid?            │
         │            └───────┬────────┬────────────┘
         │                    │ YES    │ NO
         │                    │        └─ FAIL
         │                    │
         │            ┌───────▼─────────────────────┐
         │            │  remediation_required?      │
         │            │  (Based on severity_        │
         │            │   threshold config)         │
         │            └───────┬────────┬────────────┘
         │                    │        │
         │               ┌────▼──┐  ┌──▼─────┐
         │               │  NO   │  │  YES   │
         │               └────┬──┘  └──┬─────┘
         │                    │        │
         │            ┌───────▼────┐  │
         │            │ Create     │  │
         │            │ clean      │  │
         │            │ baseline   │  │
         │            │ report     │  │
         │            └───────┬────┘  │
         │                    │        │
         │            ┌───────▼────────▼──────────┐
         │            │  AGENT 3                  │
         │            │  Code Fixer               │
         │            │                           │
         │            │  • Create isolated branch │
         │            │  • Apply fixes per rule   │
         │            │  • Run npm test           │
         │            │  • Push remediation       │
         │            │  • Create MR to feature   │
         │            └───────┬──────────────────┘
         │                    │
         │            ┌───────▼──────────────────┐
         │            │  remediation-report.json │
         │            │  status ==               │
         │            │  AWAITING_APPROVAL?      │
         │            └───────┬────────┬─────────┘
         │                    │        │
         │               ┌────▼──┐  ┌──▼─────┐
         │               │ YES   │  │  NO    │
         │               └────┬──┘  └──┬─────┘
         │                    │        │
         │            ┌───────▼────┐  │
         │            │  🛑 HALT   │  │
         │            │            │  │
         │            │  Wait for  │  │
         │            │  Developer │  │
         │            │  approval  │  │
         │            │  in GitLab/│  │
         │            │  GitHub    │  │
         │            │            │  │
         │            │  Return MR │  │
         │            │  URL to    │  │
         │            │  user      │  │
         │            └────┬───────┘  │
         │                 │          │
         │                 │          │  status ==
         │                 │          │  TESTS_FAILED?
         │                 │          │
         │                 │          ├─ FAIL
         │                 │          │  (Resubmit)
         │                 │          │
         │                 │          └─ Next Phase
         │                 │
         │  ┌──────────────┘ │
         │  │                │
         │  │  Developer:    │
         │  │  - Reviews MR  │
         │  │  - Approves    │
         │  │  - Merges into │
         │  │    feature     │
         │  │                │
         │  │  GitHub/GitLab │
         │  │  detects merge │
         │  │                │
         │  └────────┬───────┘
         │           │
         │           │ GitHub: PR closed + merged
         │           │ GitLab: Merge detected
         │
╔════════╩════════════════════════════════════════════════════════════════════╗
║                          PHASE: POST-MERGE                                   ║
║            (Triggered after developer merges remediation MR)                 ║
╚════════╦════════════════════════════════════════════════════════════════════╝
         │
    ┌────▼────────────────────────────┐
    │  Verify Merge State              │
    │                                  │
    │  • Load all 3 artifacts          │
    │  • Confirm MR merged             │
    │  • Check target branch           │
    └────┬────────────────────────────┘
         │
    ┌────▼──────────────────────┐
    │  MR merged into feature?  │
    └────┬────────────────┬─────┘
         │ YES            │ NO
         │                │
    ┌────▼────────┐    SKIP
    │             │   (Closed/rejected)
    │  AGENT 4    │
    │  Documentation
    │  & Metrics  │
    │             │
    │ • Synthesize│
    │   before/   │
    │   after     │
    │ • Update    │
    │   history   │
    │ • Generate  │
    │   report    │
    └────┬────────┘
         │
    ┌────▼──────────────────────┐
    │  Impact report created?   │
    │  history.json updated?    │
    └────┬────────────┬─────────┘
         │ YES        │ NO
         │            │
    ┌────▼────────┐ FAIL
    │  Commit to  │
    │  feature    │
    │  branch     │
    │  with       │
    │  [skip ci]  │
    │             │
    └────┬────────┘
         │
    ┌────▼──────────────┐
    │  ✅ SUCCESS       │
    │                  │
    │  Feature branch  │
    │  ready for merge │
    │  to main         │
    └───────────────────┘
```

---

## 🔄 Pre-Merge Phase Detailed Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     PRE-MERGE PHASE                         │
│              Triggered by: Feature branch push              │
│         Duration: ~5-10 minutes (varies by code size)       │
└─────────────────────────────────────────────────────────────┘

TIMELINE:
─────────

T+0s: Webhook fires
     │
     ├─ Branch name check
     │  ├─ if main/master → SKIP
     │  └─ if ai-remediation/* → SKIP
     │
     └─ Else: Proceed to Agent 1

T+30s: AGENT 1 - Context Acquisition (Read-Only)
     │
     ├─ Load ai-code-secure.yaml
     ├─ Run: git diff base...HEAD
     ├─ Map changed files to tests
     ├─ Analyze project stack (Node.js/Java)
     ├─ Determine test framework (Jest/JUnit)
     │
     └─ Output: context-report.json ✅
        └─ Contains: changed files, risk surfaces, related tests

T+2m: AGENT 2 - Vulnerability Review (Read-Only)
     │
     ├─ Load context-report.json
     ├─ Run: static_rule_scanner.py
     │  ├─ Check for CX-* rules (security)
     │  └─ Check for SQ-* rules (quality)
     ├─ AI semantic analysis
     ├─ Apply severity_threshold gate
     │  └─ Only vulnerabilities >= threshold trigger remediation
     │
     └─ Output: vulnerability-report.json ✅
        └─ Contains: findings, severity, line numbers, remediation

T+4m: DECISION GATE
     │
     ├─ remediation_required == false?
     │  │
     │  └─ YES: Jump to Post-Merge (clean commit)
     │         └─ Agent 4: Document baseline metrics
     │
     └─ remediation_required == true?
        │
        └─ YES: Proceed to Agent 3

T+5m: AGENT 3 - Code Fixer (Isolated Branch Write)
     │
     ├─ Create isolated branch: ai-remediation/feature-sha
     ├─ For each finding in vulnerability-report.json:
     │  ├─ Open source file
     │  ├─ Locate vulnerable code at line_number
     │  ├─ Apply rule-specific fix
     │  │  ├─ CX-001 (Injection): Replace eval() → safe parser
     │  │  ├─ CX-002 (Secrets): Move to process.env
     │  │  ├─ CX-003 (XSS): Replace innerHTML → textContent
     │  │  ├─ SQ-001 (Empty Catch): Add logging/rethrow
     │  │  └─ SQ-002 (Weak Crypto): MD5 → SHA256, Math.random → crypto
     │  ├─ Record before/after snippets
     │  └─ Repeat for all findings
     │
     ├─ Run test suite: npm test (or project.test_command)
     │  ├─ ✅ Tests pass → Proceed
     │  └─ ❌ Tests fail → Self-correct (max 2 attempts)
     │
     ├─ Commit: "fix(security): remediate reported findings"
     ├─ Push to: origin/ai-remediation/feature-sha
     │
     ├─ Create Merge Request:
     │  ├─ Source: ai-remediation/feature-sha
     │  ├─ Target: original feature branch
     │  ├─ Status: AWAITING_APPROVAL
     │  ├─ Description: Lists all fixes + test results
     │  └─ URL: Returned to developer
     │
     └─ Output: remediation-report.json ✅
        └─ Contains: branch, fixes applied, MR URL, test results

T+7m: 🛑 HALT
     │
     ├─ Output: "Remediation MR created. Awaiting developer approval."
     ├─ MR URL: https://github.com/owner/repo/pull/42
     │
     └─ ⏸️  Pipeline pauses
        └─ Next step depends on developer action

T+? (Dev reviews): Developer opens MR in GitHub/GitLab
     │
     ├─ Inspects proposed fixes
     ├─ Verifies no regressions
     ├─ Checks test results
     │
     └─ Decision:
        ├─ ✅ Approves & Merges
        │  └─ Triggers post-merge workflow
        │
        └─ ❌ Closes/Rejects
           └─ Feature branch unchanged (dev can retry)
```

---

## 📈 Post-Merge Phase Detailed Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     POST-MERGE PHASE                        │
│       Triggered by: MR merge (ai-remediation/* → feature)  │
│         Duration: ~2-3 minutes                              │
└─────────────────────────────────────────────────────────────┘

TIMELINE:
─────────

T+0s: Webhook fires (MR merged)
     │
     ├─ Check: source branch == ai-remediation/* ?
     │  └─ if NO → SKIP
     │
     ├─ Check: target branch == feature branch ?
     │  └─ if NO → SKIP
     │
     └─ Else: Proceed to Agent 4

T+10s: AGENT 4 - Documentation & Metrics (Docs Write)
      │
      ├─ Load all 3 artifacts:
      │  ├─ context-report.json
      │  ├─ vulnerability-report.json
      │  └─ remediation-report.json
      │
      ├─ Load historical context:
      │  └─ .ai-code-secure/history.json
      │
      ├─ Synthesize impact:
      │  ├─ Count vulnerabilities fixed
      │  ├─ Analyze severity distribution
      │  ├─ Compare before/after metrics
      │  ├─ Track cumulative trends
      │  └─ Identify patterns
      │
      ├─ Generate Markdown report:
      │  ├─ File: docs/impact-reports/impact-feature-timestamp.md
      │  ├─ Contents:
      │  │  ├─ Summary (what was fixed)
      │  │  ├─ Findings fixed (by severity)
      │  │  ├─ Before/after metrics
      │  │  ├─ Test results
      │  │  ├─ Historical trends
      │  │  └─ Recommendations
      │  │
      │  └─ Example:
      │     ┌─────────────────────────────────────┐
      │     │ Security Impact Report              │
      │     │ Branch: feature/user-auth           │
      │     │ Date: 2024-11-30                    │
      │     │                                     │
      │     │ Findings Fixed: 2 CRITICAL          │
      │     │ • CX-002: API Key to env var        │
      │     │ • SQ-002: MD5 → SHA256              │
      │     │                                     │
      │     │ Metrics:                            │
      │     │ • Vulnerabilities: 2 → 0            │
      │     │ • Test Coverage: 85% → 85%          │
      │     │ • Build Status: ✅ PASSED           │
      │     │                                     │
      │     │ Historical: 3rd fix this quarter    │
      │     └─────────────────────────────────────┘
      │
      ├─ Update history:
      │  ├─ File: .ai-code-secure/history.json
      │  ├─ Track:
      │  │  ├─ Total fixes merged
      │  │  ├─ By severity (CRITICAL, HIGH, MEDIUM, LOW)
      │  │  ├─ By category (CX-*, SQ-*)
      │  │  ├─ Trends (improving/degrading)
      │  │  ├─ Approval times
      │  │  └─ Developer patterns
      │  │
      │  └─ Example:
      │     ┌──────────────────────────────────┐
      │     │ {                                │
      │     │   "total_merges": 42,            │
      │     │   "total_fixes": 127,            │
      │     │   "by_severity": {               │
      │     │     "CRITICAL": 23,              │
      │     │     "HIGH": 42,                  │
      │     │     "MEDIUM": 62                 │
      │     │   },                             │
      │     │   "trend": "improving",          │
      │     │   "last_updated": "2024-11-30"  │
      │     │ }                                │
      │     └──────────────────────────────────┘
      │
      ├─ Commit to feature branch:
      │  ├─ Files: docs/impact-reports/*, .ai-code-secure/history.json
      │  ├─ Message: "docs(security): add post-merge impact report [skip ci]"
      │  │  └─ [skip ci] prevents pipeline re-trigger
      │  ├─ Committer: AI Code Secure Bot
      │  └─ Branch: Push to feature branch
      │
      └─ Output: Impact report ✅
         └─ Feature branch now contains:
            ├─ Remediation fixes (from Agent 3)
            ├─ Impact documentation (from Agent 4)
            └─ Ready to merge to main!

T+3m: ✅ SUCCESS
     │
     ├─ Feature branch state:
     │  ├─ ✅ Code fixes applied (from remediation MR)
     │  ├─ ✅ Vulnerabilities remediated
     │  ├─ ✅ Tests passing
     │  ├─ ✅ Impact report generated
     │  └─ ✅ History metrics updated
     │
     └─ Developer ready to:
        ├─ Create PR to main
        └─ Merge after review
```

---

## 🔀 Branch History During Workflow

```
BEFORE WORKFLOW:
└─ main
   └─ feature/user-auth (developer's work)

AFTER AGENT 1-2:
└─ main
   └─ feature/user-auth

AFTER AGENT 3 (Vulnerabilities Found):
└─ main
   └─ feature/user-auth
      └─ ai-remediation/feature-user-auth-abc123 (created by Agent 3)

DEVELOPER REVIEWS & MERGES MR:
└─ main
   └─ feature/user-auth (now includes fixes from remediation branch)

AFTER AGENT 4:
└─ main
   └─ feature/user-auth (includes fixes + impact report)

DEVELOPER CREATES PR TO MAIN:
└─ main
   ├─ feature/user-auth (ready for merge)
   └─ ...

AFTER MERGE TO MAIN:
└─ main (now has vulnerability fixes)
   └─ ...

Orphaned branches (auto-cleanup):
└─ ai-remediation/feature-user-auth-abc123 (can be deleted)
```

---

## ⏱️ Timing Breakdown

| Phase | Agent | Typical Duration | Variability |
|-------|-------|------------------|-------------|
| Setup | Orchestrator | 10s | ±5s |
| Context Acq. | Agent 1 | 30-60s | File count dependent |
| Vuln Review | Agent 2 | 1-3min | Code size dependent |
| Decision Gate | Orchestrator | <1s | — |
| Code Fixer | Agent 3 | 2-5min | Test suite duration |
| **Pre-Merge Total** | — | **5-10min** | High variability |
| **Developer Review** | — | **N/A** | Manual gate (hours/days) |
| Documentation | Agent 4 | 30-60s | Report size dependent |
| **Post-Merge Total** | — | **2-3min** | Low variability |

---

## 🛡️ Safety Checkpoints

```
Checkpoint 1: Branch Guard (Orchestrator)
├─ Verify: branch != main/master/ai-remediation/*
└─ Purpose: Prevent direct production edits

Checkpoint 2: Config Validation (Agents 1-4)
├─ Verify: ai-code-secure.yaml valid & readable
└─ Purpose: Fail-fast on configuration errors

Checkpoint 3: Artifact Chain (Orchestrator)
├─ Verify: Each agent produces valid JSON artifact
├─ Verify: Downstream agent input artifact exists
└─ Purpose: Prevent partial execution

Checkpoint 4: Git State Validation (Agent 3)
├─ Verify: Current branch == feature branch (not main)
├─ Verify: Remediation branch created successfully
└─ Purpose: Prevent accidental commits to main

Checkpoint 5: Test Verification (Agent 3)
├─ Verify: npm test passes after fixes
├─ Retry: Up to 2 self-correction attempts
└─ Purpose: Prevent regression from fixes

Checkpoint 6: MR Approval Gate (Agent 3)
├─ Verify: MR created in AWAITING_APPROVAL status
├─ Verify: Never auto-merge
└─ Purpose: Enforce human review

Checkpoint 7: Merge Detection (Orchestrator)
├─ Verify: MR actually merged before post-merge phase
└─ Purpose: Prevent documentation on closed MRs
```

---

## 📊 Agent Handoff Contracts

```
AGENT 1 → AGENT 2 Handoff:
┌─────────────────────────────────────────────┐
│ Artifact: context-report.json               │
├─────────────────────────────────────────────┤
│ ✅ Must-Have Fields:                        │
│  • metadata.feature_branch                  │
│  • metadata.base_branch                     │
│  • metadata.commit_sha                      │
│  • changed_files[] (non-empty or empty OK)  │
│  • summary                                  │
│                                             │
│ ✅ Validation:                              │
│  • Valid JSON                               │
│  • No null values in required fields         │
│  • File paths are relative to repo root     │
└─────────────────────────────────────────────┘

AGENT 2 → AGENT 3 Handoff:
┌─────────────────────────────────────────────┐
│ Artifact: vulnerability-report.json         │
├─────────────────────────────────────────────┤
│ ✅ Must-Have Fields:                        │
│  • metadata.severity_threshold              │
│  • findings[] (can be empty)                │
│  • remediation_required (boolean)           │
│                                             │
│ ✅ Per-Finding Fields (if remediation):    │
│  • id (unique within report)                │
│  • rule_id (CX-*, SQ-*)                     │
│  • file_path (relative)                     │
│  • line_number (integer)                    │
│  • snippet (exact vulnerable code)          │
│  • remediation_plan (concrete steps)        │
│                                             │
│ ✅ Validation:                              │
│  • Valid JSON                               │
│  • remediation_required matches findings    │
│  • Line numbers are within file             │
│  • Snippets match file contents             │
└─────────────────────────────────────────────┘

AGENT 3 → AGENT 4 Handoff:
┌─────────────────────────────────────────────┐
│ Artifact: remediation-report.json           │
├─────────────────────────────────────────────┤
│ ✅ Must-Have Fields:                        │
│  • remediation_branch (created by Agent 3)  │
│  • feature_branch (target for fixes)        │
│  • status (AWAITING_APPROVAL/TESTS_FAILED)  │
│  • test_result (PASSED/FAILED)              │
│  • merge_request.iid (MR ID)                │
│  • merge_request.url (MR link)              │
│  • fixes[] (before/after snippets)          │
│                                             │
│ ✅ Validation:                              │
│  • Valid JSON                               │
│  • status matches actual MR state           │
│  • Branch exists in git                     │
│  • MR URL is valid                          │
│  • Snippets are exact from files            │
└─────────────────────────────────────────────┘

ALL AGENTS → ORCHESTRATOR Handoff:
┌─────────────────────────────────────────────┐
│ ✅ Exit Codes:                              │
│  • 0 = Success, proceed to next             │
│  • 1 = Failure, halt pipeline                │
│                                             │
│ ✅ Artifact Persistence:                    │
│  • All artifacts in .ai-code-secure/        │
│  • Artifacts retained for 14 days           │
│  • CI uploads as build artifacts            │
│                                             │
│ ✅ Error Reporting:                         │
│  • Errors logged to stdout/stderr           │
│  • CI collects logs for debugging           │
│  • Failure reason clear to developer        │
└─────────────────────────────────────────────┘
```

---

## 🔀 Alternative Paths

### Path A: Clean Commit (No Vulnerabilities)
```
Agent 1 → Agent 2 → remediation_required == false
                     ↓
                  Skip Agent 3
                     ↓
                  Agent 4 (Baseline)
                     ↓
                  Impact report (clean commit)
                     ↓
                  ✅ Feature ready for main
```

### Path B: Vulnerabilities Found → Developer Rejects
```
Agent 1 → Agent 2 → Agent 3 (MR created)
                     ↓
                  Developer closes MR
                     ↓
                  Workflow: AWAITING_APPROVAL → REJECTED
                     ↓
                  Feature branch unchanged
                     ↓
                  Developer can retry/manually fix
```

### Path C: Fixes Break Tests
```
Agent 1 → Agent 2 → Agent 3
                     ├─ Apply fixes
                     ├─ Run tests → FAIL
                     ├─ Self-correct (attempt 1)
                     ├─ Run tests → FAIL
                     ├─ Self-correct (attempt 2)
                     ├─ Run tests → FAIL
                     ↓
                  MR created with Draft: prefix
                  test_result: FAILED
                     ↓
                  Developer reviews, fixes manually
```

### Path D: Stale Findings (Code Changed)
```
Agent 1 → Agent 2 (finds issues at line X)
                     ↓
                  Agent 3
                  ├─ Read file at line X
                  ├─ Snippet doesn't match
                  ├─ Record: SKIPPED_STALE
                     ↓
                  Developer likely already fixed
                  or code changed between runs
```

