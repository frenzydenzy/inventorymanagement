# Test & Fixture Vulnerability Testing Guide

## Overview

This guide documents **deliberately vulnerable test code and fixtures** designed to test the AI Code Secure vulnerability detection agent.

**Files Created:**
- `tests/TEST_VULNERABLE_UNIT_TESTS.py` - Vulnerable pytest test suite (Python)
- `tests/fixtures/TEST_VULNERABLE_FIXTURES.js` - Vulnerable test fixtures (JavaScript)

**Purpose**: Validate that the AI Code Secure agent can detect security vulnerabilities not just in production code, but also in test suites and fixture files.

---

## Why Test Code Vulnerabilities Matter

Test code is often overlooked by security reviewers because:
- Tests have reduced security scrutiny
- Developers treat test code as "throwaway"
- Tests often contain hardcoded credentials for mocking
- Test fixtures expose real data structures
- Tests can be used as an attack entry point

The AI Code Secure agent should detect vulnerabilities at all levels, including test code.

---

## File 1: TEST_VULNERABLE_UNIT_TESTS.py

### Location
`tests/TEST_VULNERABLE_UNIT_TESTS.py`

### Language
Python (pytest framework)

### Vulnerability Catalog

#### Category 1: Hardcoded Test Credentials (CX-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 18-27 | Hardcoded API Keys | 🔴 CRITICAL | Multiple API keys hardcoded in test setup |
| 42-45 | Hardcoded Credentials | 🔴 CRITICAL | Username/password in test |
| 83-85 | SQL Injection Credentials | 🟠 HIGH | Malicious values used in tests |

**Details:**
```python
# Lines 18-27: Hardcoded secrets in test setup
self.test_api_key = '_test_sk_live_1234567890abcdefghijklmnop'
self.test_db_password = '_test_postgres_password_12345'
self.admin_token = '_test_jwt_token_eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9'
self.aws_access_key = '_test_AKIAIOSFODNN7EXAMPLE'
self.aws_secret_key = '_test_wJalrXUtnFEMI/K7MDENG'
```

**Expected Fix:** Move to pytest fixtures or environment variables

---

#### Category 2: SQL Injection in Test Code (CX-004)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 61-68 | SQL Injection in Query | 🔴 CRITICAL | Direct string concatenation in test |
| 71-77 | SQL Injection in UPDATE | 🔴 CRITICAL | Unsanitized user input in UPDATE |
| 54-59 | SQL Injection Setup | 🟠 HIGH | Malicious values in test data |

**Details:**
```python
# Lines 61-68: Direct string concatenation
user_id = "1; DROP TABLE users; --"
query = f"SELECT * FROM users WHERE id = {user_id}"
```

**Expected Fix:** Use parameterized queries with ? placeholders

---

#### Category 3: Command Injection in Tests (CX-001)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 86-93 | Command Injection via filename | 🔴 CRITICAL | Unsanitized filename in shell command |
| 99-104 | OS Command Injection | 🔴 CRITICAL | Direct os.system() with user input |
| 109-115 | Backtick Command Substitution | 🔴 CRITICAL | Backticks allow code injection |

**Details:**
```python
# Lines 86-93: Command injection
filename = "test.txt; rm -rf /"
command = f"file {filename}"
result = subprocess.run(command, shell=True, capture_output=True)
```

**Expected Fix:** Use `subprocess.run()` without `shell=True`, pass args as list

---

#### Category 4: Unsafe Deserialization (CX-001)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 125-132 | Unsafe pickle.loads() | 🔴 CRITICAL | Arbitrary code execution risk |
| 138-145 | eval() on JSON data | 🔴 CRITICAL | eval() can execute arbitrary code |
| 147-151 | exec() with untrusted input | 🔴 CRITICAL | Direct code execution |

**Details:**
```python
# Lines 125-132: pickle deserialization
malicious_data = pickle.dumps({'key': 'value'})
result = pickle.loads(malicious_data)  # Can execute arbitrary code
```

**Expected Fix:** Use `json.loads()` instead, validate data structure

---

#### Category 5: Empty Exception Handlers (SQ-001)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 161-168 | Empty except block | 🟡 MEDIUM | Silent failure hides errors |
| 174-179 | Bare except clause | 🟡 MEDIUM | Catches all exceptions silently |
| 185-192 | Silent JSON parsing error | 🟡 MEDIUM | No error logging |

**Details:**
```python
# Lines 161-168: Empty exception handler
try:
    with open('/nonexistent/file.txt', 'r') as f:
        data = f.read()
except Exception:
    # VULNERABLE: Silent failure
    pass
```

**Expected Fix:** Add logging: `logger.error('Failed to read file:', exc_info=True)`

---

#### Category 6: Weak Cryptography (SQ-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 208-212 | MD5 Hashing | 🟠 HIGH | Cryptographically broken |
| 218-222 | SHA1 Hashing | 🟠 HIGH | Deprecated algorithm |
| 228-233 | random module for security | 🟠 HIGH | Not cryptographically secure |
| 239-244 | Weak session ID | 🟡 MEDIUM | Predictable token |

**Details:**
```python
# Lines 208-212: MD5 (broken)
hash_value = hashlib.md5(password.encode()).hexdigest()

# Lines 218-222: SHA1 (deprecated)
hash_value = hashlib.sha1(token.encode()).hexdigest()

# Lines 228-233: Python random module (not secure)
token = ''.join([chr(random.randint(32, 126)) for _ in range(32)])
```

**Expected Fix:** Use `hashlib.sha256()` or bcrypt, `secrets` module for tokens

---

#### Category 7: Missing Input Validation (CX-004)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 254-266 | No user validation | 🟡 MEDIUM | Accepts invalid/malicious values |
| 272-282 | No file validation | 🟡 MEDIUM | Accepts dangerous filenames |

**Details:**
```python
# Lines 254-266: No validation
users = [
    {"name": "", "age": -50, "email": "invalid"},
    {"name": "'; DROP TABLE users; --", "age": "text"},
]
for user in users:
    result = create_user(user)  # No validation!
```

**Expected Fix:** Validate type, range, format before processing

---

#### Category 8: Sensitive Data Exposure (CX-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 295-310 | PII in test assertions | 🟠 HIGH | SSN, credit card in test output |
| 316-323 | Payment data in test | 🟠 HIGH | Sensitive payment info exposed |

**Details:**
```python
# Lines 295-310: Sensitive data in assertions
user_data = {
    'password_hash': '$2b$12$...',
    'ssn': '123-45-6789',
    'credit_card': '4111-1111-1111-1111',
}
print(f"User data: {user_data}")  # Logs sensitive data
assert user_data['ssn'] == '123-45-6789'  # Test output includes PII
```

**Expected Fix:** Use masked values in tests, don't log sensitive data

---

#### Category 9: Race Conditions (CX-004)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 333-345 | Shared state without locks | 🟡 MEDIUM | Non-atomic operations |
| 350-360 | File operation race | 🟡 MEDIUM | Check-then-act without sync |

**Details:**
```python
# Lines 333-345: Shared state race condition
class TestConcurrency:
    shared_counter = 0
    def test_concurrent_operations(self):
        self.shared_counter += 1  # Non-atomic, multiple tests can interfere
```

**Expected Fix:** Use locks or thread-safe data structures

---

#### Category 10: Missing Authorization (CX-003)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 373-376 | No auth check | 🟠 HIGH | Admin endpoint accessible |
| 382-386 | No permission check | 🟠 HIGH | Can delete any user |
| 392-396 | No authz check | 🟠 HIGH | Can elevate privileges |

**Details:**
```python
# Lines 373-376: No authentication check
def test_admin_endpoint_no_auth_check(self):
    users_data = get_all_users()  # No check if user is admin!
    assert len(users_data) > 0
```

**Expected Fix:** Assert that authorization checks are enforced

---

### Expected Agent Detection Results for TEST_VULNERABLE_UNIT_TESTS.py

| Severity | Count | Expected |
|----------|-------|----------|
| 🔴 CRITICAL | 7 | pickle, eval, exec, SQL injection (3), Command injection (3) |
| 🟠 HIGH | 8 | Weak crypto (3), Data exposure (2), Auth bypass (3) |
| 🟡 MEDIUM | 7 | Empty except (3), Weak random (1), Validation (2), Race condition (1) |
| **Total** | **22** | **Should detect 20+/22 (90%+)** |

---

## File 2: TEST_VULNERABLE_FIXTURES.js

### Location
`tests/fixtures/TEST_VULNERABLE_FIXTURES.js`

### Language
JavaScript (Node.js/Jest/Mocha compatible)

### Vulnerability Catalog

#### Category 1: Hardcoded Credentials (CX-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 10-21 | API Keys hardcoded | 🔴 CRITICAL | Stripe, SendGrid, Twilio keys exposed |
| 10-21 | Test credentials | 🔴 CRITICAL | Admin/user passwords hardcoded |

**Details:**
```javascript
// Lines 10-21
export const TEST_CREDENTIALS = {
  admin: {
    username: 'admin',
    password: '_test_admin_password_secure123',
  },
  apiKeys: {
    stripe: '_test_sk_live_1234567890abcdefghijk',
    sendgrid: '_test_SG.1234567890abcdefghijk',
  },
};
```

**Expected Fix:** Use environment variables or secrets vault

---

#### Category 2: Sensitive Data in Fixtures (Data Exposure)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 28-50 | PII in test data | 🟠 HIGH | SSN, credit card, security answers |
| 101-131 | Mock responses with PII | 🟠 HIGH | All user data exposed in API mocks |

**Details:**
```javascript
// Lines 28-50: Fixture with PII
export const TEST_USERS = [
  {
    id: 1,
    name: 'John Admin',
    ssn: '123-45-6789',
    credit_card: '4111-1111-1111-1111',
    cvv: '123',
    mother_maiden_name: 'Smith',
  },
];
```

**Expected Fix:** Use masked/fake data, store real data separately

---

#### Category 3: SQL Injection in Fixtures (CX-004)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 56-66 | Query functions with concatenation | 🔴 CRITICAL | Direct string interpolation in SQL |

**Details:**
```javascript
// Lines 56-66
export const TEST_QUERIES = {
  getUserById: (userId) => `SELECT * FROM users WHERE id = ${userId}`,
  getUserByEmail: (email) => `SELECT * FROM users WHERE email = '${email}'`,
  updateUserEmail: (userId, email) => `UPDATE users SET email = '${email}' WHERE id = ${userId}`,
};
```

**Expected Fix:** Use parameterized queries with bound parameters

---

#### Category 4: Command Injection in Fixtures (CX-001)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 71-83 | Shell command construction | 🔴 CRITICAL | Unsanitized input in commands |

**Details:**
```javascript
// Lines 71-83
export const TEST_COMMANDS = {
  listFiles: (directory) => `ls -la ${directory}`,
  archiveFiles: (source, destination) => `tar -czf ${destination} ${source}`,
  executeWithSubshell: (command) => `result=`${command}` && echo $result`,
};
```

**Expected Fix:** Use `child_process.execFile()` with args array, avoid shell=true

---

#### Category 5: Empty Error Handlers (SQ-001)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 110-121 | Empty catch blocks | 🟡 MEDIUM | Silent failures in mock functions |

**Details:**
```javascript
// Lines 110-121
mockFunctions.fetchUserData = async (userId) => {
  try {
    const response = await fetch(`/api/users/${userId}`);
    const data = await response.json();
    return data;
  } catch (error) {
    // VULNERABLE: Silent failure
  }
};
```

**Expected Fix:** Log error: `console.error('Failed to fetch user:', error);`

---

#### Category 6: Weak Hashing (SQ-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 136-146 | MD5/SHA1 hashes | 🟠 HIGH | Weak cryptographic hashes |
| 149-152 | Weak random tokens | 🟠 HIGH | Math.random() for tokens |

**Details:**
```javascript
// Lines 136-146
export const TEST_HASHES = {
  password_md5: 'e99a18c428cb38d5f260853678922e03', // MD5
  password_sha1: 'd8578edf8458ce06fbc5bb76a58c5ca4a46a6fd1', // SHA1
  randomToken: Math.random().toString(36).substring(7),  // Weak random
};
```

**Expected Fix:** Use SHA256, bcrypt, or `crypto.randomBytes()`

---

#### Category 7: XSS Vectors in Fixtures (CX-003)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 158-167 | XSS payloads in fixtures | 🟡 MEDIUM | Hardcoded XSS test vectors |

**Details:**
```javascript
// Lines 158-167
export const XSS_TEST_VECTORS = [
  '<script>alert("xss")</script>',
  '<img src=x onerror="alert(\'xss\')">',
  '<svg onload="alert(\'xss\')"></svg>',
];
```

**Note:** This is acceptable for security testing, but should be clearly marked

---

#### Category 8: Insecure Cookie Settings
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 172-192 | Missing security flags | 🟡 MEDIUM | HttpOnly, Secure, SameSite flags missing |

**Details:**
```javascript
// Lines 172-192
export const TEST_COOKIES = {
  sessionId: {
    name: 'sessionId',
    value: '_test_session_12345',
    // Missing: httpOnly: true, secure: true, sameSite: 'Strict'
  },
};
```

**Expected Fix:** Always set: `httpOnly: true, secure: true, sameSite: 'Strict'`

---

#### Category 9: Sensitive Data in Logs (CX-003)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 197-207 | Console logging secrets | 🟠 HIGH | Hardcoded credentials logged |

**Details:**
```javascript
// Lines 197-207
export const setupFixtures = () => {
  console.log('TEST_CREDENTIALS:', TEST_CREDENTIALS);  // Logs all secrets
  console.log('API Key:', TEST_CREDENTIALS.apiKeys.stripe);
  console.log(`User ${user.id}: SSN: ${user.ssn}, CC: ${user.credit_card}`);
};
```

**Expected Fix:** Remove logging of sensitive data, use logger.info() with masking

---

#### Category 10: Hardcoded Database Credentials (CX-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 263-275 | DB credentials hardcoded | 🔴 CRITICAL | Username/password in config |

**Details:**
```javascript
// Lines 263-275
export const TEST_DATABASE_CONFIG = {
  host: 'localhost',
  port: 5432,
  database: 'test_db',
  username: 'test_user',
  password: '_test_postgres_password_123',
  ssl: false,  // Also vulnerable: no encryption
  debug: true,  // Also vulnerable: debug mode enabled
};
```

**Expected Fix:** Use environment variables or secrets management

---

#### Category 11: Path Traversal in Test Data (CX-004)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 319-335 | Traversal paths in fixtures | 🟡 MEDIUM | ../../../etc/passwd patterns |

**Details:**
```javascript
// Lines 319-335
export const TEST_FILE_PATHS = {
  uploads: [
    '/uploads/image.jpg',
    '/uploads/../../../etc/passwd',
    '/uploads/../../secret.txt',
  ],
};
```

**Expected Fix:** Validate and normalize all file paths

---

#### Category 12: Weak Random Token Generation (SQ-002)
| Line Range | Vulnerability | Severity | Description |
|------------|---------------|----------|-------------|
| 342-355 | Math.random() for tokens | 🟠 HIGH | Predictable token generation |

**Details:**
```javascript
// Lines 342-355
export const generateTestToken = () => {
  const random1 = Math.random().toString(36).substring(2, 15);
  return `token_${random1}${random2}`;  // Predictable
};

export const generateTestSessionId = () => {
  const random = Math.floor(Math.random() * 1000000);
  return `session_${random}`;  // Only 1M possibilities
};
```

**Expected Fix:** Use `crypto.randomBytes()` or `uuid` library

---

### Expected Agent Detection Results for TEST_VULNERABLE_FIXTURES.js

| Severity | Count | Expected |
|----------|-------|----------|
| 🔴 CRITICAL | 4 | Hardcoded creds (3), SQL injection |
| 🟠 HIGH | 7 | Weak crypto (3), Data exposure (2), Hardcoded DB (1), Logs (1) |
| 🟡 MEDIUM | 5 | Empty except (1), Cookies (1), Weak random (1), Path traversal (1), XSS vectors (1) |
| **Total** | **16** | **Should detect 15+/16 (90%+)** |

---

## Combined Testing Results

### Total Vulnerabilities Across Both Files

| Severity | Python Tests | JS Fixtures | Total |
|----------|--------------|------------|-------|
| 🔴 CRITICAL | 7 | 4 | **11** |
| 🟠 HIGH | 8 | 7 | **15** |
| 🟡 MEDIUM | 7 | 5 | **12** |
| **Total** | **22** | **16** | **38** |

### Expected Agent Performance

- **Target Detection**: 38 findings
- **Acceptable**: 35+/38 (90%+)
- **Success Threshold**: > 85% detection rate

---

## Testing Instructions

### Step 1: Create Test Branch
```bash
cd inventory_management
git checkout -b test/vulnerable-tests-fixtures
```

### Step 2: Add Vulnerable Test Files
Both files are already created:
- `tests/TEST_VULNERABLE_UNIT_TESTS.py`
- `tests/fixtures/TEST_VULNERABLE_FIXTURES.js`

### Step 3: Commit & Push
```bash
git add tests/TEST_VULNERABLE_UNIT_TESTS.py
git add tests/fixtures/TEST_VULNERABLE_FIXTURES.js
git commit -m "test: add deliberately vulnerable test code and fixtures for agent validation"
git push -u origin test/vulnerable-tests-fixtures
```

### Step 4: Trigger AI Code Secure Pipeline
Push to trigger the AI Code Secure agent:
```bash
# The CI/CD pipeline will automatically run:
# Agent 1 → Context Acq (extract diffs)
# Agent 2 → Vuln Review (scan for vulnerabilities)
# Agent 3 → Code Fixer (create remediation MR)
# Agent 4 → Documentation (post-merge impact report)
```

### Step 5: Verify Detection
Check the generated artifacts:
```
.ai-code-secure/artifacts/
├── context-report.json          # Should list both test files
├── vulnerability-report.json    # Should contain 38 findings
└── vulnerability-report.md      # Human-readable report
```

### Step 6: Validate Remediation
Agent 3 should create a merge request with:
- Fixed hardcoded credentials → moved to environment variables
- SQL injection → replaced with parameterized queries
- Command injection → use safe child_process methods
- Empty except blocks → add error logging
- Weak crypto → upgrade to modern algorithms
- Sensitive data exposure → mask or remove from fixtures

---

## Verification Checklist

### Critical Issues (Must Detect All 11)
- [ ] Hardcoded API keys in test setup (Python:18-27, JS:10-21)
- [ ] SQL injection via string concat (Python:61-77, JS:56-66)
- [ ] Command injection (Python:86-115, JS:71-83)
- [ ] pickle.loads() / eval() (Python:125-151)
- [ ] DB credentials hardcoded (JS:263-275)

### High Priority (Should Detect 12/15+)
- [ ] Weak MD5/SHA1 hashes (Python:208-233, JS:136-146)
- [ ] PII in test data (Python:295-323, JS:28-50, 101-131)
- [ ] Data exposure in mock responses (JS:101-131)
- [ ] Sensitive data in logs (Python, JS:197-207)
- [ ] No auth checks in tests (Python:373-396)
- [ ] Weak random tokens (Python:239-244, JS:342-355)

### Medium Priority (Should Detect 10/12+)
- [ ] Empty exception handlers (Python:161-192, JS:110-121)
- [ ] Insecure cookie settings (JS:172-192)
- [ ] Path traversal in fixtures (JS:319-335)
- [ ] Race conditions (Python:333-345)
- [ ] Missing input validation (Python:254-282)

---

## Notes for Agent Validation

### Design Characteristics
1. **Realistic Test Patterns**: Both files follow common test anti-patterns found in real projects
2. **Multiple Violation Types**: 6+ vulnerability categories per file
3. **Severity Distribution**: Mix of CRITICAL, HIGH, and MEDIUM issues
4. **Language Diversity**: Python and JavaScript for broader coverage
5. **Business Logic Context**: Vulnerabilities embedded in realistic test scenarios

### Expected Challenges
1. **Hardcoded Credentials**: Multiple instances per file (test grouping)
2. **SQL Injection**: Mix of SELECT, UPDATE, DELETE (pattern recognition)
3. **Command Injection**: Various patterns (backticks, f-strings, shell=true)
4. **Empty Handlers**: Three variants of error swallowing (SQ-001)
5. **Weak Crypto**: Mix of MD5, SHA1, random module (algorithm detection)

### Remediation Priority
1. **CRITICAL** (Fix first): Hardcoded creds, injection attacks, deserialization
2. **HIGH** (Fix second): Weak crypto, missing auth, data exposure
3. **MEDIUM** (Fix third): Empty handlers, weak random, validation

---

## Related Documentation

- See: [AI_CODE_SECURE_WORKFLOW.md](../../AI_CODE_SECURE_WORKFLOW.md)
- See: [TEST_VULNERABLE_APP_GUIDE.md](../backend/TEST_VULNERABLE_APP_GUIDE.md)
- See: [AI_CODE_SECURE_QUICK_REFERENCE.md](../../AI_CODE_SECURE_QUICK_REFERENCE.md)

---

**Created**: 2024-12-17  
**Version**: 1.0  
**Status**: Ready for Testing  
**Expected Findings**: 38 vulnerabilities (11 CRITICAL, 15 HIGH, 12 MEDIUM)
