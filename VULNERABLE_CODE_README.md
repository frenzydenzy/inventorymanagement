# Vulnerable Code for Security Testing

This directory contains **intentionally vulnerable code** designed for testing the AI Code Secure vulnerability detection agent. **DO NOT USE THIS CODE IN PRODUCTION**.

## Overview

This test suite includes vulnerabilities across multiple categories and languages:

### Backend (Python/Flask)

#### `vulnerable_auth.py`
1. **SQL Injection** - Direct string concatenation in queries
2. **Command Injection** - Unsanitized shell commands
3. **Hardcoded Credentials** - API keys and passwords in source code
4. **Unsafe Deserialization** - pickle.loads() with untrusted data
5. **Weak Cryptography** - MD5 password hashing without salt
6. **Path Traversal** - No validation of file paths
7. **Cross-Site Scripting (XSS)** - Rendering unsanitized HTML
8. **Broken Access Control** - Missing authorization checks
9. **LDAP Injection** - Unsanitized LDAP filters
10. **Insecure Random** - Using random instead of secrets module
11. **Insufficient Logging** - Missing security event logs
12. **Dangerous Functions** - Using eval() with user input

#### `vulnerable_flask_app.py`
1. **XXE (XML External Entity)** - Parsing untrusted XML
2. **YAML Deserialization** - Unsafe YAML loading
3. **Insecure Direct Object Reference (IDOR)** - No authorization
4. **Broken Function-Level Access Control** - Missing role checks
5. **Debug Mode Enabled** - DEBUG=True in production
6. **Insecure File Upload** - No type/path validation
7. **Pickle Deserialization** - Arbitrary code execution
8. **Insecure Cryptography** - ECB mode encryption
9. **Insufficient Logging** - No login attempt logging
10. **Open Redirect** - Unvalidated redirect targets
11. **Insecure Cookie Settings** - Missing security flags
12. **CSRF Protection Missing** - No token validation
13. **Sensitive Data in Logs** - Logging PII/payment data
14. **Exposed Internal APIs** - No authentication required
15. **Missing Security Headers** - No CSP, X-Frame-Options, etc.
16. **SQL Injection in ORM** - Improper use of text()
17. **Command Injection** - shell=True with unsanitized input
18. **Weak Authentication** - Insufficient checks
19. **Hardcoded Secrets** - API keys in source
20. **Insecure Password Hashing** - MD5 without salt
21. **Missing Input Validation** - No type/format checking
22. **Excessive Data Exposure** - Returning all fields in API
23. **Race Conditions** - Non-atomic operations
24. **Vulnerable Dependencies** - Using untrusted libraries
25. **Missing Timeouts** - DoS via hanging requests

#### `vulnerable_graphql.py`
1. **GraphQL Injection** - Unsanitized query construction
2. **Hardcoded DB Credentials** - Credentials in source
3. **Missing Field Authorization** - Sensitive fields exposed
4. **Weak Authentication** - Insufficient checks
5. **No Query Depth Limit** - DoS via nested queries
6. **N+1 Query Problem** - Inefficient batching
7. **No Rate Limiting** - Brute force vulnerability
8. **Weak Password Validation** - No strength requirements
9. **Unvalidated Input** - Command injection via arguments
10. **Sensitive Error Messages** - Exposing system info
11. **Unencrypted Subscriptions** - WebSocket without auth
12. **Introspection Enabled** - Schema discovery possible
13. **Weak Pagination** - No maximum result limits
14. **No CSRF Protection** - Cross-site attacks possible
15. **JWT Secret Exposed** - Hardcoded secret key

### Frontend (TypeScript/React)

#### `frontend/src/vulnerable/VulnerableComponents.tsx`
1. **Cross-Site Scripting (XSS)** - dangerouslySetInnerHTML with user input
2. **Hardcoded API Credentials** - API keys in source code
3. **Insecure Direct Object Reference (IDOR)** - No access control verification
4. **Sensitive Data in Local Storage** - Storing passwords/tokens
5. **SQL Injection** - Unsanitized query parameters
6. **Command Injection** - Unsanitized filename handling
7. **Path Traversal** - No path validation
8. **Weak Random Generation** - Math.random() for security
9. **Missing CSRF Protection** - No CSRF tokens
10. **Eval Usage** - Direct eval() of user input
11. **Prototype Pollution** - Unsafe object merging
12. **Open Redirect** - Unvalidated window.location.href
13. **Missing Input Validation** - No email/input checks
14. **Sensitive Data in URL** - Query parameters with PII
15. **Race Conditions** - Non-atomic state updates

## Testing Guide

To test your security agent:

1. **Stage the vulnerable files**:
   ```bash
   git add backend/vulnerable_*.py
   git add frontend/src/vulnerable/
   ```

2. **Run your security detection agent** to identify vulnerabilities

3. **Verify detection accuracy**:
   - Each file is documented with numbered vulnerabilities
   - Cross-reference detected issues against this list
   - Adjust your agent's detection rules as needed

4. **Test remediation**:
   - Fix detected vulnerabilities
   - Run agent again to verify fixes
   - Commit remediation work

## Vulnerability Reference

The vulnerable code demonstrates:

- **OWASP Top 10** vulnerabilities
- **CWE** (Common Weakness Enumeration) issues
- **CVSS** (Common Vulnerability Scoring System) scenarios
- Python-specific security issues
- JavaScript/React security issues
- GraphQL security issues
- Flask/Web framework issues

## Notes

- All vulnerabilities are intentional and documented
- Code is NOT functional - designed only for static analysis testing
- Each vulnerability includes inline comments explaining the issue
- Use these files to calibrate your security agent's detection accuracy
- Remove these files before merging to main branch

## Cleanup

After testing, remove vulnerable code:
```bash
git rm backend/vulnerable_*.py
git rm -r frontend/src/vulnerable/
git commit -m "Remove intentional vulnerabilities after testing"
```
