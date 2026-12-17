# Security Testing Checklist for AI Code Secure Agent

**Current Branch:** `feature/code-for-testing`  
**Commit:** See git history

## Test Files Overview

Your security detection agent should identify vulnerabilities across 5 test files containing **67 intentional security issues**:

| File | Type | Location | Vulnerabilities |
|------|------|----------|-----------------|
| `vulnerable_auth.py` | Python Backend | `backend/` | 12 issues |
| `vulnerable_flask_app.py` | Python Web Framework | `backend/` | 25 issues |
| `vulnerable_graphql.py` | Python GraphQL | `backend/` | 15 issues |
| `VulnerableComponents.tsx` | TypeScript/React | `frontend/src/vulnerable/` | 15 issues |
| **Total** | **Multi-stack** | **Full Stack** | **~67 issues** |

---

## Vulnerability Categories to Test

### Authentication & Authorization (13 issues)
- [ ] Missing authorization checks (IDOR)
- [ ] Broken function-level access control
- [ ] Weak authentication logic
- [ ] Missing field-level authorization
- [ ] Insufficient authentication in GraphQL

### Injection Attacks (10 issues)
- [ ] SQL Injection (direct query concatenation)
- [ ] SQL Injection (ORM misuse)
- [ ] Command Injection
- [ ] GraphQL Injection
- [ ] LDAP Injection
- [ ] XXE (XML External Entity)
- [ ] YAML deserialization code execution

### Cryptography & Secrets (12 issues)
- [ ] Hardcoded API keys
- [ ] Hardcoded database passwords
- [ ] Hardcoded JWT secrets
- [ ] Weak password hashing (MD5)
- [ ] Insecure encryption (ECB mode)
- [ ] Weak random number generation
- [ ] Predictable token generation

### Data Exposure (8 issues)
- [ ] Sensitive data in localStorage
- [ ] Sensitive data in URLs
- [ ] Excessive API data exposure
- [ ] Sensitive data in logs
- [ ] Exposed internal APIs
- [ ] Missing field authorization

### Cross-Site Attacks (5 issues)
- [ ] Cross-Site Scripting (XSS) - dangerouslySetInnerHTML
- [ ] Cross-Site Scripting (XSS) - template injection
- [ ] Cross-Site Request Forgery (CSRF) - missing tokens
- [ ] Open Redirect vulnerabilities
- [ ] Cross-site parameter pollution

### Deserialization & Code Execution (4 issues)
- [ ] Unsafe pickle deserialization
- [ ] eval() with user input
- [ ] Unsafe YAML loading
- [ ] XXE via XML parsing

### Misconfiguration (8 issues)
- [ ] Debug mode enabled
- [ ] Insecure file upload
- [ ] Missing security headers
- [ ] Insecure cookie settings (no HttpOnly/Secure/SameSite)
- [ ] No query depth limits (GraphQL DoS)
- [ ] No rate limiting
- [ ] Insecure SSL verification

### Input Validation (5 issues)
- [ ] Missing input validation
- [ ] No path validation (path traversal)
- [ ] No filename validation
- [ ] Weak password requirements
- [ ] Unvalidated redirect targets

### Logic & Race Conditions (2 issues)
- [ ] Check-then-act race conditions
- [ ] Non-atomic operations

---

## Testing Workflow

### Phase 1: Static Analysis
Run your security detection agent on the test files:

```bash
# Run your agent on specific vulnerable files
your-agent scan backend/vulnerable_auth.py
your-agent scan backend/vulnerable_flask_app.py
your-agent scan backend/vulnerable_graphql.py
your-agent scan frontend/src/vulnerable/VulnerableComponents.tsx

# Or scan all vulnerabilities
your-agent scan backend/vulnerable_*.py
your-agent scan frontend/src/vulnerable/
```

### Phase 2: Validation
Compare agent findings against documented vulnerabilities:

```
Expected: 67 total vulnerabilities
Target Coverage: >95%
Acceptable False Positives: <5%
```

### Phase 3: Category Assessment
Your agent should accurately categorize findings by:
- Severity (Critical, High, Medium, Low)
- Type (SQL Injection, XSS, etc.)
- CWE ID
- OWASP category
- Programming language

### Phase 4: Remediation Testing
After running your agent:

1. Fix a subset of vulnerabilities
2. Re-run agent to verify detection accuracy
3. Confirm fixed vulnerabilities no longer appear
4. Check for false negatives

---

## Expected Detection Results

### Critical Severity (Should detect all)
- SQL Injection attacks
- Hardcoded credentials
- XXE vulnerabilities
- Insecure deserialization
- eval() with user input
- Command injection
- XSS vulnerabilities

### High Severity (Should detect most)
- Missing CSRF protection
- Broken access control
- Weak crypto usage
- Insecure random generation
- Missing input validation
- Path traversal

### Medium Severity (Detection important)
- Weak password validation
- Missing security headers
- Insecure cookie settings
- Insufficient logging
- Exposed internal data
- Race conditions

### Low Severity (Nice to have)
- Debug mode enabled
- Weak error messages
- Suboptimal patterns

---

## Verification Checklist

- [ ] Agent identifies SQL injection vulnerabilities
- [ ] Agent finds hardcoded secrets/credentials
- [ ] Agent detects XSS issues (dangerouslySetInnerHTML, template injection)
- [ ] Agent flags missing CSRF protection
- [ ] Agent finds authorization bypass issues
- [ ] Agent detects unsafe deserialization
- [ ] Agent identifies weak cryptography
- [ ] Agent finds path traversal vulnerabilities
- [ ] Agent detects command injection
- [ ] Agent flags dangerous functions (eval, exec, etc.)
- [ ] Agent identifies missing input validation
- [ ] Agent finds race conditions
- [ ] Agent detects open redirects
- [ ] Agent identifies sensitive data exposure
- [ ] Agent flags broken access control

---

## Notes for Testing

1. **Intentional Vulnerabilities**: All issues are documented inline with comments
2. **Non-Functional Code**: Code is for analysis only, not meant to run
3. **Realistic Patterns**: Vulnerabilities follow real-world patterns
4. **Multi-Stack**: Tests cover Python, Flask, GraphQL, React, TypeScript
5. **Progressive Difficulty**: Issues range from obvious to subtle

---

## After Testing

Clean up test files when done:

```bash
git reset HEAD VULNERABLE_CODE_README.md backend/vulnerable_*.py frontend/src/vulnerable/
git checkout -- VULNERABLE_CODE_README.md backend/vulnerable_*.py frontend/src/vulnerable/
rm -rf backend/vulnerable_*.py frontend/src/vulnerable/ VULNERABLE_CODE_README.md SECURITY_TESTING_CHECKLIST.md
```

Or if committed to history:

```bash
git revert HEAD~1  # Revert vulnerable code commit
git revert HEAD    # Revert to previous state
```

---

## Troubleshooting

**Agent not detecting any vulnerabilities?**
- Verify agent is analyzing the correct file paths
- Check agent supports Python and TypeScript analysis
- Ensure agent can parse React JSX syntax
- Verify test files were properly staged

**Too many false positives?**
- Review documented vulnerabilities
- Adjust detection rules/thresholds
- Check for expected vs. unexpected patterns

**Missing specific vulnerability types?**
- Refer to VULNERABLE_CODE_README.md for exact location
- Cross-reference with line numbers in source files
- Verify detection rules for that specific CWE

---

**Environment variables:** `tests/fixtures/hahahhahdhf.js` reads its key from `API_KEY` (set it in the environment; never commit its value).

**Questions?** Refer to VULNERABLE_CODE_README.md for detailed vulnerability descriptions.
