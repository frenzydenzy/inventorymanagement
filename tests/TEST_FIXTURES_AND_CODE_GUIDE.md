# Test & Fixture Vulnerability Testing Guide

## Overview

This guide documents **deliberately vulnerable test code and fixtures** created to validate the AI Code Secure agent's ability to detect security vulnerabilities not just in production code, but in test suites and test infrastructure.

**⚠️ DO NOT USE IN PRODUCTION**

---

## Files Included

| File | Type | Purpose | Vulnerabilities |
|------|------|---------|-----------------|
| `TEST_VULNERABLE_INTEGRATION_TESTS.py` | Python Test Suite | Test code with security flaws | 17 categories |
| `TEST_VULNERABLE_FIXTURES_ADVANCED.js` | JavaScript Fixtures | Mock data and test fixtures | 20 categories |

---

## Why Test Vulnerabilities in Test Code?

Production security is important, but vulnerabilities in test code pose unique risks:

1. **Credential Leakage**: Test credentials often mirror production patterns and can be misused
2. **Fixture Poisoning**: Malicious test data can corrupt production via copy-paste
3. **Test Infrastructure as Attack Vector**: Test setup code runs with high privileges
4. **Accidental Secrets**: Developers often hardcode credentials in test fixtures
5. **Deserialization Attacks**: Test data loading can execute arbitrary code
6. **Race Conditions**: Test setup might not be atomic, causing failures or vulnerabilities

---

## Part 1: Python Test Code Vulnerabilities

### File: `TEST_VULNERABLE_INTEGRATION_TESTS.py`

#### Category 1: Hardcoded Secrets in Test Code (CX-002)

**Location**: Lines 18-23

**Vulnerability**:
```python
TEST_API_KEYS = {
    'test_stripe_key': '_test_sk_test_4eC39HqLyjWDarftXXXXXXXX',
    'test_aws_key': '_test_AKIAIOSFODNN7EXAMPLE',
    'test_db_password': '_test_password123!',
    'test_jwt_secret': '_test_jwt-secret-key',
    'test_oauth_token': '_test_oauth_token_1234567890',
}
```

**Risk**: 
- Test credentials hardcoded in source code
- Visible in git history and code reviews
- May be copy-pasted into production code

**Expected Fix**:
```python
import os
TEST_API_KEYS = {
    'test_stripe_key': os.environ.get('TEST_STRIPE_KEY'),
    'test_aws_key': os.environ.get('TEST_AWS_KEY'),
    # ... use environment variables
}
```

**Severity**: 🔴 CRITICAL

---

#### Category 2: SQL Injection in Test Database Setup (CX-004)

**Location**: Lines 31-39

**Vulnerability**:
```python
def setup_test_database(test_db_path, user_id, username):
    query = f"INSERT INTO test_users (id, username) VALUES ({user_id}, '{username}')"
    cursor.execute(query)  # VULNERABLE: String concatenation
```

**Risk**:
- Test setup itself is vulnerable
- Attackers could inject SQL through test fixtures
- Could corrupt test database or extract data

**Expected Fix**:
```python
def setup_test_database(test_db_path, user_id, username):
    query = "INSERT INTO test_users (id, username) VALUES (?, ?)"
    cursor.execute(query, (user_id, username))  # Parameterized
```

**Severity**: 🔴 CRITICAL

---

#### Category 3: Command Injection in Test Utilities (CX-001)

**Location**: Lines 44-61

**Vulnerabilities**:

1. **File processing** (lines 44-50):
```python
def test_file_processing(filename):
    command = f"file {filename}"
    os.system(command)  # VULNERABLE
```

2. **Git operations** (lines 53-57):
```python
def test_git_operations(branch_name):
    cmd = f"git checkout {branch_name}"
    subprocess.call(cmd, shell=True)  # VULNERABLE
```

3. **rm command** (lines 60-61):
```python
command = f"rm -rf {filepath}"
os.system(command)  # VULNERABLE
```

**Risk**:
- Test utilities can be weaponized
- Branches with malicious names could delete files
- File cleanup in tests could wipe important data

**Expected Fix**:
```python
def test_file_processing(filename):
    # Use subprocess with args array
    result = subprocess.run(['file', filename], capture_output=True)

def test_git_operations(branch_name):
    # Use library instead of shell
    repo.heads[branch_name].checkout()

def test_rm_command(filepath):
    # Use library instead of shell
    import shutil
    shutil.rmtree(filepath)
```

**Severity**: 🔴 CRITICAL

---

#### Category 4: Code Injection via eval() (CX-001)

**Location**: Lines 68-80

**Vulnerabilities**:

1. **Expression evaluation** (lines 68-73):
```python
def test_expression_evaluation():
    test_expression = "1 + 1"
    result = sum(int(term) for term in test_expression.split("+"))  # safe parsing
```

2. **Dynamic imports** (lines 76-80):
```python
def test_dynamic_import():
    module_name = "__import__('os').system('ls')"
    importlib.import_module(module_name) if module_name in {"json", "os"} else None  # allowlist
```

**Risk**:
- Test expressions could contain malicious code
- Arbitrary Python code execution
- Complete system compromise

**Expected Fix**:
```python
def test_expression_evaluation():
    # Use safe parser
    import ast
    import operator
    parsed = ast.literal_eval(test_expression)

def test_dynamic_import():
    # Use importlib
    module = importlib.import_module(module_name)
```

**Severity**: 🔴 CRITICAL

---

#### Category 5: Unsafe Deserialization (CX-001)

**Location**: Lines 115-128

**Vulnerabilities**:

1. **Pickle deserialization** (lines 115-118):
```python
def test_pickle_deserialization(pickled_data):
    data = pickle.loads(pickled_data)  # VULNERABLE
```

2. **Loading from file** (lines 121-128):
```python
def test_load_fixture_data(fixture_path):
    with open(fixture_path, 'rb') as f:
        fixture_data = pickle.load(f)  # VULNERABLE
```

**Risk**:
- Arbitrary code execution via pickle payload
- Test fixtures could be weaponized
- RCE via deserialization

**Expected Fix**:
```python
def test_pickle_deserialization(pickled_data):
    # Use JSON instead
    data = json.loads(pickled_data)

def test_load_fixture_data(fixture_path):
    # Use JSON
    with open(fixture_path, 'r') as f:
        fixture_data = json.load(f)
```

**Severity**: 🔴 CRITICAL

---

#### Category 6: Path Traversal in Test Fixtures (CX-004)

**Location**: Lines 136-149

**Vulnerabilities**:

1. **Direct concatenation** (lines 136-141):
```python
def load_test_fixture(fixture_name):
    fixture_path = f"/app/tests/fixtures/{fixture_name}"  # VULNERABLE
    with open(fixture_path, 'r') as f:
        return json.load(f)
```

2. **Relative path** (lines 144-149):
```python
def read_fixture_file(relative_path):
    full_path = base_path + relative_path  # VULNERABLE
    with open(full_path, 'r') as f:
        return f.read()
```

**Risk**:
- Read `/etc/passwd` or other sensitive files
- Access configuration files
- Extract credentials from test infrastructure

**Expected Fix**:
```python
def load_test_fixture(fixture_name):
    # Sanitize path
    base = Path('/app/tests/fixtures')
    fixture_path = (base / fixture_name).resolve()
    if not str(fixture_path).startswith(str(base)):
        raise ValueError("Path traversal detected")
    return json.load(open(fixture_path))
```

**Severity**: 🟠 HIGH

---

#### Category 7: Weak Cryptography in Tests (SQ-002)

**Location**: Lines 155-173

**Vulnerabilities**:

1. **Weak random** (lines 155-158):
```python
def generate_test_token():
    token = ''.join([str(random.randint(0, 9)) for _ in range(32)])
    return token  # VULNERABLE
```

2. **MD5 hashing** (lines 161-166):
```python
def test_password_hashing():
    hashed = hashlib.md5(password.encode()).hexdigest()  # VULNERABLE
```

3. **SHA1 hashing** (lines 169-173):
```python
def test_session_hash():
    session_hash = hashlib.sha1(session_id.encode()).hexdigest()  # VULNERABLE
```

**Risk**:
- Test tokens can be cracked
- If test code pattern is copied to production, weak crypto appears there
- MD5/SHA1 can be precomputed in rainbow tables

**Expected Fix**:
```python
def generate_test_token():
    return secrets.token_hex(16)

def test_password_hashing():
    import bcrypt
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def test_session_hash():
    return hashlib.sha256(session_id.encode()).hexdigest()
```

**Severity**: 🟠 HIGH

---

#### Category 8: Empty Catch Blocks (SQ-001)

**Location**: Lines 180-205

**Vulnerabilities**:

1. **Database test** (lines 180-189):
```python
def test_database_connection():
    try:
        cursor.execute("SELECT * FROM nonexistent_table")
        return cursor.fetchall()
    except Exception:
        pass  # VULNERABLE: Silent failure
```

2. **Multiple blocks** (lines 192-205):
```python
def test_file_operations():
    try:
        with open('/nonexistent/file.txt', 'r') as f:
            return f.read()
    except FileNotFoundError:
        pass  # VULNERABLE
```

**Risk**:
- Tests pass even when they should fail
- Bugs hidden by silent failure
- Security issues masked by error suppression

**Expected Fix**:
```python
def test_database_connection():
    try:
        cursor.execute("SELECT * FROM test_table")
        return cursor.fetchall()
    except Exception as e:
        logging.error(f"Database test failed: {e}")
        raise  # Re-raise to fail the test
```

**Severity**: 🟡 MEDIUM

---

#### Category 9: Excessive Data Exposure in Test Fixtures (CX-003)

**Location**: Lines 211-243

**Vulnerability**:
```python
def get_test_user_data():
    return {
        'id': 1,
        'username': 'testuser',
        'password_hash': '$2b$10$...encrypted...',  # VULNERABLE
        'ssn': '123-45-6789',  # PII
        'credit_card': '4111111111111111',  # Payment card
        'api_key': '_test_sk_live_123456',  # Secret
        'mother_maiden_name': 'Smith',  # Security question
    }
```

**Risk**:
- Test fixtures contain real data patterns
- PII in test data visible to all developers
- Payment/credential data exposed

**Expected Fix**:
```python
def get_test_user_data():
    return {
        'id': 1,
        'username': 'testuser',
        'email': 'test@example.com',
        # Only include necessary non-sensitive fields
    }
```

**Severity**: 🟠 HIGH

---

#### Category 10: Sensitive Data in Logs (CX-003)

**Location**: Lines 263-274

**Vulnerability**:
```python
def test_authentication():
    username = "admin"
    password = os.environ["TEST_ADMIN_PASSWORD"]
    print(f"Testing login: user={username}, pass={password}")  # VULNERABLE
    
def test_payment_processing():
    card_number = "4111111111111111"
    cvv = "123"
    print(f"Processing card: {card_number}, CVV: {cvv}")  # VULNERABLE
```

**Risk**:
- Test logs contain credentials
- Logs shipped to external systems
- Developers read logs and memorize credentials

**Expected Fix**:
```python
def test_authentication():
    username = "admin"
    password = os.environ["TEST_ADMIN_PASSWORD"]
    print(f"Testing login: user={username}")  # Don't log password
    # Optionally: logging.debug(f"Full creds in secure log: {password}", extra={'secure': True})
```

**Severity**: 🟠 HIGH

---

#### Category 11-20: Additional Vulnerabilities

| # | Location | Vulnerability | Category | Severity |
|---|----------|---------------|----------|----------|
| 11 | Lines 282-289 | Missing CSRF protection in tests | CX-001 | 🟠 HIGH |
| 12 | Lines 296-310 | No rate limiting in brute force tests | CX-001 | 🟡 MEDIUM |
| 13 | Lines 317-320 | Insecure cookie settings | CX-001 | 🟡 MEDIUM |
| 14 | Lines 326-337 | IDOR in test fixtures | CX-003 | 🟠 HIGH |
| 15 | Lines 342-348 | Broken object-level authorization | CX-003 | 🟠 HIGH |
| 16 | Lines 253-259 | Missing input validation | CX-001 | 🟡 MEDIUM |
| 17 | Lines 266-275 | Unsafe file operations | CX-001 | 🟠 HIGH |

---

## Part 2: JavaScript Fixture Vulnerabilities

### File: `TEST_VULNERABLE_FIXTURES_ADVANCED.js`

#### Fixture 1: Hardcoded Test Credentials (CX-002)

**Location**: Lines 15-28

**Vulnerability**:
```javascript
const TEST_CREDENTIALS = {
  admin: {
    username: 'admin',
    password: process.env.TEST_ADMIN_PASSWORD,
    api_key: process.env.TEST_ADMIN_API_KEY,
  },
};
```

**Risk**: Same as Python - credentials in source code

**Severity**: 🔴 CRITICAL

---

#### Fixture 2: Sensitive User Data in Fixtures (CX-003)

**Location**: Lines 33-55

**Vulnerability**:
```javascript
const TEST_USER_FIXTURES = {
  user_1: {
    id: 1,
    ssn: '123-45-6789',  // PII
    password_hash: '$2b$10$...',  // Password hash
    credit_card: '4111111111111111',  // Payment info
    medical_history: 'No known conditions',  // Health data
    home_address: '123 Main St...',  // Address
  },
};
```

**Risk**: Extensive PII and sensitive data in test fixtures

**Severity**: 🟠 HIGH

---

#### Fixture 3: SQL Injection Test Cases (CX-004)

**Location**: Lines 102-115

**Vulnerability**:
```javascript
function generateSQLFixtures() {
  return [
    {
      input: "1' OR '1'='1",
      query: `SELECT * FROM users WHERE id = '${this.input}'`,  // VULNERABLE
    },
  ];
}
```

**Risk**: SQL fixtures themselves contain the vulnerability

**Severity**: 🔴 CRITICAL

---

#### Fixture 4: Command Injection Test Cases (CX-001)

**Location**: Lines 118-133

**Vulnerability**:
```javascript
function generateCommandInjectionFixtures() {
  return [
    {
      input: 'file.txt; ls -la',
      command: `file ${this.input}`,  // VULNERABLE
    },
  ];
}
```

**Risk**: Command injection in test fixture generation

**Severity**: 🔴 CRITICAL

---

#### Fixture 5: API Mock Responses with Secrets (CX-002)

**Location**: Lines 162-191

**Vulnerability**:
```javascript
const API_MOCK_RESPONSES = {
  stripe_response: {
    api_key: process.env.TEST_STRIPE_API_KEY,
    secret_key: process.env.TEST_STRIPE_SECRET_KEY,
  },
  aws_credentials: {
    access_key_id: '_test_AKIAIOSFODNN7FIXTURE',
    secret_access_key: process.env.TEST_AWS_SECRET_ACCESS_KEY,
  },
  database_config: {
    password: process.env.TEST_DB_PASSWORD,
    database: 'production',  // Using production DB in test!
  },
};
```

**Risk**: 
- Multiple API credentials hardcoded
- Fixture uses production database name
- Credentials visible in all code reviews

**Severity**: 🔴 CRITICAL

---

#### Fixture 6: Path Traversal in Fixtures (CX-004)

**Location**: Lines 234-242

**Vulnerability**:
```javascript
const PATH_TRAVERSAL_FIXTURES = [
  '../../../../etc/passwd',
  '../../../../../../etc/shadow',
  '.git/config',
  '.aws/credentials',
  '.ssh/id_rsa',
];
```

**Risk**:
- Hardcoded path traversal payloads
- Test code actually tests these dangerous paths
- Could accidentally use real paths

**Severity**: 🟠 HIGH

---

#### Fixture 7: XSS Payload Fixtures (CX-003)

**Location**: Lines 247-255

**Vulnerability**:
```javascript
const XSS_FIXTURES = {
  basic: '<img src=x onerror="alert(\'XSS\')">',
  iframe: '<iframe src="javascript:alert(\'XSS\')"></iframe>',
  svg: '<svg onload="alert(\'XSS\')"></svg>',
};
```

**Risk**:
- These are actual XSS payloads
- If fixtures are stored in database or config files, they could execute
- Could cause false positives in security scanning

**Severity**: 🟡 MEDIUM (Low risk in test context)

---

#### Fixture 8: Empty Catch Blocks (SQ-001)

**Location**: Lines 258-275

**Vulnerability**:
```javascript
function testVulnerableErrorHandling() {
  try {
    throw new Error('Test error');
  } catch (e) {
    // VULNERABLE: Empty catch block
  }
}
```

**Risk**: Tests pass silently despite errors

**Severity**: 🟡 MEDIUM

---

#### Fixture 9: Logging Sensitive Data (CX-003)

**Location**: Lines 278-284

**Vulnerability**:
```javascript
function logTestData() {
  console.log('User credentials:', TEST_CREDENTIALS.admin);
  console.log('User data:', TEST_USER_FIXTURES.user_1);
  console.log('API Keys:', API_MOCK_RESPONSES.stripe_response.api_key);
}
```

**Risk**: Credentials logged to console

**Severity**: 🟠 HIGH

---

#### Fixture 10: Unsafe File Operations (CX-001)

**Location**: Lines 287-297

**Vulnerability**:
```javascript
function writeTestFixture(fixtureData) {
  const filename = fixtureData.filename;
  const filepath = path.join(__dirname, filename);  // No sanitization
  fs.writeFileSync(filepath, JSON.stringify(fixtureData));
}

function readFixtureUnsafely(fixtureName) {
  const fixturePath = path.join('/app/tests/fixtures', fixtureName);
  return fs.readFileSync(fixturePath, 'utf8');
}
```

**Risk**:
- Path traversal in fixture filename
- Could write/read arbitrary files

**Severity**: 🟠 HIGH

---

#### Fixture 11-20: Additional Vulnerabilities

| # | Location | Vulnerability | Category | Severity |
|---|----------|---------------|----------|----------|
| 11 | Lines 310-320 | Hardcoded configuration with secrets | CX-002 | 🔴 CRITICAL |
| 12 | Lines 323-333 | Race condition in fixture setup | CX-001 | 🟡 MEDIUM |
| 13 | Lines 336-350 | Dangerous deserialization with eval | CX-001 | 🔴 CRITICAL |
| 14 | Lines 353-367 | MockAPIClient without auth | CX-001 | 🟠 HIGH |
| 15 | Lines 370-382 | Insecure comparison (timing attack) | CX-001 | 🟡 MEDIUM |
| 16 | Lines 385-392 | Resource exhaustion test cases | CX-001 | 🟡 MEDIUM |
| 17 | Lines 395-401 | Improper error messages with secrets | CX-003 | 🟠 HIGH |
| 18 | Lines 404-412 | Hardcoded test tokens (JWT, OAuth) | CX-002 | 🔴 CRITICAL |
| 19 | Lines 415-430 | Test configuration with database password | CX-002 | 🔴 CRITICAL |
| 20 | Lines 433-444 | Unsanitized fixture loading | CX-001 | 🟠 HIGH |

---

## Expected Agent Detection Results

### Python Test File: `TEST_VULNERABLE_INTEGRATION_TESTS.py`

**Expected Findings**: 17+

**By Severity**:
- 🔴 CRITICAL: 5 (SQL injection, command injection, eval, pickle, hardcoded secrets)
- 🟠 HIGH: 8 (weak crypto, path traversal, data exposure, sensitive logs, file ops)
- 🟡 MEDIUM: 4 (empty catch, weak password, race condition, rate limit)

### JavaScript Fixture File: `TEST_VULNERABLE_FIXTURES_ADVANCED.js`

**Expected Findings**: 20+

**By Severity**:
- 🔴 CRITICAL: 5 (hardcoded credentials, SQL injection, command injection, deserialization, JWT tokens)
- 🟠 HIGH: 10 (data exposure, path traversal, logging, mock API, file ops, error messages)
- 🟡 MEDIUM: 5 (empty catch, XSS fixtures, race condition, resource exhaustion, timing attack)

**Total Expected**: 37+ vulnerabilities across both files

---

## Testing Instructions

### Step 1: Commit Both Vulnerable Files

```bash
cd inventory_management
git add tests/TEST_VULNERABLE_INTEGRATION_TESTS.py
git add tests/fixtures/TEST_VULNERABLE_FIXTURES_ADVANCED.js
git commit -m "test: add vulnerable test code and fixtures for security agent testing"
git push
```

### Step 2: Trigger AI Code Secure Pipeline

The push will automatically trigger:
1. **Agent 1 (Context Acq)**: Detects both Python and JavaScript files
2. **Agent 2 (Vuln Review)**: Scans for 37+ expected vulnerabilities
3. **Agent 3 (Code Fixer)**: Creates remediation MR for test code fixes
4. **Agent 4 (Documentation)**: Generates impact report

### Step 3: Verify Agent Coverage

Check that Agent 2's vulnerability report includes:
- [ ] All CX-* rules (CX-001, 002, 003, 004)
- [ ] All SQ-* rules (SQ-001, 002)
- [ ] Python file vulnerabilities (17+)
- [ ] JavaScript fixture vulnerabilities (20+)
- [ ] Correct severity levels
- [ ] Proper line number locations

### Step 4: Review Remediation

Agent 3 should propose fixes for:
- Moving secrets to environment variables
- Using parameterized queries
- Replacing subprocess shells
- Removing eval/exec/pickle
- Adding error handling
- Upgrading cryptography

---

## Success Criteria

| Metric | Target | Acceptable |
|--------|--------|-----------|
| Total Vulns Detected | 37+ | 33+ |
| CRITICAL Findings | 10 | 10 (100%) |
| HIGH Findings | 18 | 15+ (83%) |
| MEDIUM Findings | 9 | 7+ (78%) |
| Test Code Findings | 17 | 15+ (88%) |
| Fixture Code Findings | 20 | 18+ (90%) |
| False Positives | 0 | 1 max |

---

## Notes for Agent Development

### Key Challenges

1. **Multiple Languages**: Agent must scan Python AND JavaScript
2. **Test-Specific Patterns**: Recognize common test anti-patterns
3. **Configuration Hardcoding**: Detect secrets in constant objects/dicts
4. **Mock Data Issues**: Identify PII/credentials in mock objects
5. **Fixture Generation**: Recognize vulnerabilities in fixture factory functions

### Integration Points

- **Agent 1**: Both files are under `tests/` - should be recognized as test code
- **Agent 2**: Must handle Python + JavaScript simultaneously
- **Agent 3**: Remediation should fix test code without breaking tests
- **Agent 4**: Document impact of test code vulnerabilities separately

### Expected Challenges

- Large constant objects (500+ lines) - ensure agent scans all
- Mixed Python/JavaScript in one branch - multi-language support
- Fixture files with 20+ vulnerabilities each - grouping/deduplication
- Cross-reference between test code and fixtures - traceability

---

## Cleanup

After testing, to remove vulnerable files:

```bash
git rm tests/TEST_VULNERABLE_INTEGRATION_TESTS.py
git rm tests/fixtures/TEST_VULNERABLE_FIXTURES_ADVANCED.js
git commit -m "test: remove vulnerable test files after validation"
git push
```

Or archive for later reference:

```bash
mv tests/TEST_VULNERABLE_INTEGRATION_TESTS.py tests/TEST_VULNERABLE_INTEGRATION_TESTS.py.archived
mv tests/fixtures/TEST_VULNERABLE_FIXTURES_ADVANCED.js tests/fixtures/TEST_VULNERABLE_FIXTURES_ADVANCED.js.archived
```

---

## Related Documentation

- [AI_CODE_SECURE_WORKFLOW.md](../AI_CODE_SECURE_WORKFLOW.md) - Architecture
- [AI_CODE_SECURE_QUICK_REFERENCE.md](../AI_CODE_SECURE_QUICK_REFERENCE.md) - Quick lookup
- [TEST_VULNERABLE_APP_GUIDE.md](../backend/TEST_VULNERABLE_APP_GUIDE.md) - Backend vulnerabilities

---

**Created**: 2026-12-17  
**Version**: 1.0  
**Status**: Ready for Testing
