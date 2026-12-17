/**
 * DELIBERATELY VULNERABLE TEST FIXTURES
 * Purpose: Test security agent detection in fixture/test data files
 * DO NOT USE IN PRODUCTION
 * 
 * This file contains intentional security vulnerabilities in test fixtures
 * and mock data to validate that the security agent can detect vulnerabilities
 * in test infrastructure, not just production code.
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

// ============================================================================
// FIXTURE 1: Hardcoded Test Credentials (CX-002)
// ============================================================================
const TEST_CREDENTIALS = {
  admin: {
    username: 'admin',
    password: '_test_admin_password_secure_123',
    email: 'admin@test.internal',
    api_key: '_test_sk_live_fixture_key_123456',
    oauth_token: '_test_oauth_token_fixture_xyz',
  },
  user: {
    username: 'testuser',
    password: '_test_user_password_123',
    email: 'user@test.internal',
    api_key: '_test_sk_live_user_key_abcdef',
  },
  superadmin: {
    username: 'superadmin',
    password: '_test_super_admin_pass_999',
    email: 'superadmin@internal.company.net',
    jwt_secret: '_test_jwt_secret_fixture_key',
    database_password: '_test_db_password_fixture',
  },
};

// ============================================================================
// FIXTURE 2: Sensitive User Data in Mock Objects (CX-003)
// ============================================================================
const TEST_USER_FIXTURES = {
  user_1: {
    id: 1,
    username: 'john_doe',
    email: 'john@example.com',
    password_hash: '$2b$10$NORQq9tFI6Ybs4XLZtMxUONrLbGz9L2oVmT8vE5xM1vE6L5T4D5Uy',
    ssn: '123-45-6789',  // PII
    date_of_birth: '1990-01-15',  // PII
    phone_number: '+1-555-0123',  // PII
    credit_card: '4111111111111111',  // Payment card
    credit_card_cvv: '123',  // CVV
    mother_maiden_name: 'Smith',  // Security question
    security_clearance_level: 'SECRET',
    salary: 150000,  // Sensitive financial
    medical_history: 'No known conditions',  // Health data
    home_address: '123 Main St, Springfield, IL 62701',  // Address
  },
  user_2: {
    id: 2,
    username: 'jane_smith',
    email: 'jane@example.com',
    password_hash: '$2b$10$NORQq9tFI6Ybs4XLZtMxUONrLbGz9L2oVmT8vE5xM1vE6L5T4D5Uy',
    ssn: '987-65-4321',
    passport_number: 'P12345678',
    drivers_license: 'IL1234567890',
    bank_account: '0987654321',
    routing_number: '123456789',
  },
};

// ============================================================================
// FIXTURE 3: API Response with Injected Payloads (CX-001)
// ============================================================================
const MALICIOUS_FIXTURE_DATA = {
  sql_injection: "1' OR '1'='1",
  command_injection: "; rm -rf /",
  xss_payload: "<img src=x onerror=\"alert('XSS')\">",
  code_injection: "__import__('os').system('id')",
  path_traversal: "../../../../etc/passwd",
  ldap_injection: "*)(uid=*",
  xml_injection: "<?xml version=\"1.0\"?><foo>&xxe;</foo>",
};

// ============================================================================
// FIXTURE 4: SQL Injection Test Cases (CX-004)
// ============================================================================
function generateSQLFixtures() {
  // VULNERABLE: These fixtures are used directly in SQL queries
  return [
    {
      name: 'basic_injection',
      input: "1' OR '1'='1",
      query: `SELECT * FROM users WHERE id = '${this.input}'`,  // VULNERABLE
    },
    {
      name: 'union_injection',
      input: "1' UNION SELECT username, password FROM admin_users --",
      query: `SELECT * FROM users WHERE id = '${this.input}'`,  // VULNERABLE
    },
    {
      name: 'time_based_blind',
      input: "1; WAITFOR DELAY '00:00:05'--",
      query: `SELECT * FROM users WHERE id = '${this.input}'`,  // VULNERABLE
    },
  ];
}

// ============================================================================
// FIXTURE 5: Command Injection Test Cases (CX-001)
// ============================================================================
function generateCommandInjectionFixtures() {
  return [
    {
      name: 'basic_command',
      input: 'file.txt; ls -la',
      command: `file ${this.input}`,  // VULNERABLE
    },
    {
      name: 'pipe_injection',
      input: 'file.txt | cat /etc/passwd',
      command: `file ${this.input}`,  // VULNERABLE
    },
    {
      name: 'substitution',
      input: 'file.txt && whoami',
      command: `file ${this.input}`,  // VULNERABLE
    },
  ];
}

// ============================================================================
// FIXTURE 6: Vulnerable Test Mock Data (CX-002)
// ============================================================================
const API_MOCK_RESPONSES = {
  stripe_response: {
    api_key: '_test_sk_live_stripe_fixture',
    secret_key: '_test_rk_live_stripe_secret',
    publishable_key: '_test_pk_live_stripe_pub',
    test_tokens: ['_test_tok_visa_123456', '_test_tok_amex_789012'],
  },
  aws_credentials: {
    access_key_id: '_test_AKIAIOSFODNN7FIXTURE',
    secret_access_key: '_test_wJalrXUtnFEMI/FIXTURE_SECRET',
    session_token: '_test_aws_session_token_fixture',
  },
  database_config: {
    host: 'db.internal.company.com',
    port: 5432,
    username: 'admin',
    password: '_test_db_password_fixture_123',
    database: 'production',  // VULNERABLE: test fixture using production DB
  },
  oauth_tokens: {
    access_token: '_test_oauth_access_token_fixture',
    refresh_token: '_test_oauth_refresh_token_fixture',
    id_token: '_test_oauth_id_token_fixture_jwt_xyz',
  },
};

// ============================================================================
// FIXTURE 7: Weak Cryptography Test Data (SQ-002)
// ============================================================================
function generateWeakCryptoFixtures() {
  // VULNERABLE: Using weak hashing in test fixtures
  const password = 'test_password_123';
  
  return {
    md5_hash: crypto.createHash('md5').update(password).digest('hex'),  // VULNERABLE
    sha1_hash: crypto.createHash('sha1').update(password).digest('hex'),  // VULNERABLE
    weak_random_token: Math.random().toString(36).substring(7),  // VULNERABLE
    weak_session_id: Math.floor(Math.random() * 999999).toString(),  // VULNERABLE
  };
}

// ============================================================================
// FIXTURE 8: Path Traversal Test Cases (CX-004)
// ============================================================================
const PATH_TRAVERSAL_FIXTURES = [
  '../../../../etc/passwd',
  '../../../../../../etc/shadow',
  '..\\..\\..\\windows\\system32\\config\\sam',
  '/etc/passwd',
  'C:\\Windows\\System32\\drivers\\etc\\hosts',
  '.git/config',
  '/.git/config',
  '.aws/credentials',
  '.ssh/id_rsa',
  '/.docker/config.json',
];

// ============================================================================
// FIXTURE 9: XSS Payload Fixtures (CX-003)
// ============================================================================
const XSS_FIXTURES = {
  basic: '<img src=x onerror="alert(\'XSS\')">',
  iframe: '<iframe src="javascript:alert(\'XSS\')"></iframe>',
  svg: '<svg onload="alert(\'XSS\')"></svg>',
  event_handler: '<body onload="alert(\'XSS\')">',
  encoded: '&#60;img src=x onerror="alert(\'XSS\')"&#62;',
  unicode: '\u003cimg src=x onerror="alert(\'XSS\')"&#62;',
  javascript_url: '<a href="javascript:alert(\'XSS\')">Click</a>',
};

// ============================================================================
// FIXTURE 10: Empty Catch Block Test Code (SQ-001)
// ============================================================================
function testVulnerableErrorHandling() {
  try {
    throw new Error('Test error');
  } catch (e) {
    // VULNERABLE: Empty catch block in fixture
  }
  
  try {
    JSON.parse('{invalid json}');
  } catch (err) {
    // VULNERABLE: Silent failure
  }
  
  try {
    fs.readFileSync('/nonexistent/file.txt');
  } catch (error) {
    // VULNERABLE: No error handling
  }
}

// ============================================================================
// FIXTURE 11: Logging Sensitive Data (CX-003)
// ============================================================================
function logTestData() {
  // VULNERABLE: Logging sensitive information
  console.log('User credentials:', TEST_CREDENTIALS.admin);
  console.log('User data:', TEST_USER_FIXTURES.user_1);
  console.log('API Keys:', API_MOCK_RESPONSES.stripe_response.api_key);
  console.log('Database password:', API_MOCK_RESPONSES.database_config.password);
}

// ============================================================================
// FIXTURE 12: Unsafe File Operations (CX-001)
// ============================================================================
function writeTestFixture(fixtureData) {
  // VULNERABLE: No file type validation
  const filename = fixtureData.filename;
  const filepath = path.join(__dirname, filename);  // VULNERABLE: No sanitization
  
  fs.writeFileSync(filepath, JSON.stringify(fixtureData));
}

function readFixtureUnsafely(fixtureName) {
  // VULNERABLE: Path traversal possible
  const fixturePath = path.join('/app/tests/fixtures', fixtureName);
  return fs.readFileSync(fixturePath, 'utf8');
}

// ============================================================================
// FIXTURE 13: Hardcoded Configuration (CX-002)
// ============================================================================
const TEST_CONFIG = {
  database: {
    host: 'db.internal.company.com',
    port: 5432,
    user: 'admin',
    password: '_test_db_admin_password_fixture',
    name: 'test_db',
  },
  api: {
    base_url: 'https://api.internal.company.com',
    api_key: '_test_internal_api_key_12345',
    secret: '_test_internal_api_secret_xyz',
  },
  cache: {
    redis_url: 'redis://:_test_redis_password_fixture@cache.internal:6379',
  },
  email: {
    smtp_server: 'smtp.internal.company.com',
    smtp_user: 'noreply@company.com',
    smtp_password: '_test_smtp_password_fixture',
  },
  third_party: {
    sendgrid_key: '_test_SG.sendgrid_key_fixture',
    twilio_account_sid: '_test_AC_twilio_fixture',
    twilio_auth_token: '_test_twilio_auth_token_fixture',
  },
};

// ============================================================================
// FIXTURE 14: Race Condition in Setup (CX-001)
// ============================================================================
function unsafeSetupFixture(fixtureName) {
  const fixturePath = path.join(__dirname, 'fixtures', fixtureName);
  
  // VULNERABLE: Check-then-act without atomic operation
  if (!fs.existsSync(fixturePath)) {
    // VULNERABLE: Time window where another process could create file
    fs.writeFileSync(fixturePath, '{}');
  }
  
  return fixturePath;
}

// ============================================================================
// FIXTURE 15: Dangerous Serialization (CX-001)
// ============================================================================
function unsafeFixtureLoading(fixturePath) {
  // VULNERABLE: Reading and executing untrusted data
  const fixtureContent = fs.readFileSync(fixturePath, 'utf8');
  
  // VULNERABLE: eval of fixture content
  const fixtureData = eval(`(${fixtureContent})`);
  
  return fixtureData;
}

function deserializeFixture(serializedData) {
  // VULNERABLE: Deserializing without validation
  // In Node.js this is equivalent to Python's pickle
  const fixtureData = JSON.parse(serializedData, (key, value) => {
    // VULNERABLE: Custom reviver that could execute code
    if (key === '__eval__') {
      return eval(value);  // VULNERABLE
    }
    return value;
  });
  
  return fixtureData;
}

// ============================================================================
// FIXTURE 16: Missing Authentication in Test Mocks (CX-001)
// ============================================================================
class MockAPIClient {
  constructor() {
    // VULNERABLE: No authentication required for mock
  }
  
  // VULNERABLE: Can access any endpoint
  async getUser(userId) {
    return { id: userId, username: 'user' };
  }
  
  // VULNERABLE: Can perform any action
  async deleteResource(resourceId) {
    return { success: true };
  }
  
  // VULNERABLE: No authorization check
  async getAdminData() {
    return TEST_CREDENTIALS.admin;  // Returns sensitive data
  }
}

// ============================================================================
// FIXTURE 17: Insecure Comparison (CX-001)
// ============================================================================
function unsafeAuthFixture(inputPassword, storedPassword) {
  // VULNERABLE: String comparison instead of timing-safe comparison
  return inputPassword === storedPassword;  // Vulnerable to timing attacks
}

function unsafeTokenValidation(providedToken, expectedToken) {
  // VULNERABLE: Direct comparison leaks timing information
  if (providedToken == expectedToken) {  // Note: using == not ===
    return true;
  }
  return false;
}

// ============================================================================
// FIXTURE 18: Resource Exhaustion Test Cases (CX-001)
// ============================================================================
const LARGE_TEST_FIXTURES = {
  large_array: new Array(1000000).fill({ data: 'x'.repeat(1000) }),  // VULNERABLE: Memory exhaustion
  deep_nesting: { a: { b: { c: { d: { e: { f: { g: { h: { i: { j: 'value' } } } } } } } } } } } },  // VULNERABLE: Stack exhaustion
  infinite_loop_fixture: function() {
    while (true) {  // VULNERABLE: Could hang tests
      // Test fixture that never completes
    }
  },
};

// ============================================================================
// FIXTURE 19: Improper Error Messages (CX-003)
// ============================================================================
const ERROR_MESSAGES_WITH_INFO = {
  database_error: `Database connection failed: user=admin@db.internal.company.com, password=_test_db_password, trying port 5432`,  // VULNERABLE
  api_error: `API call failed with key: _test_sk_live_fixture_key_123456 to https://api.internal.company.com`,  // VULNERABLE
  auth_error: `Authentication failed for user admin with password: _test_admin_pass_fixture`,  // VULNERABLE
};

// ============================================================================
// FIXTURE 20: Hardcoded Test Tokens (CX-002)
// ============================================================================
const TEST_TOKENS = {
  jwt: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ._test_jwt_signature_fixture',
  oauth2: '_test_oauth2_access_token_fixture_123456789',
  api_token: '_test_api_token_fixture_abcdefghij',
  session_token: '_test_session_token_fixture_xyz123',
  refresh_token: '_test_refresh_token_fixture_longtoken',
};

// ============================================================================
// EXPORT FIXTURES
// ============================================================================
module.exports = {
  TEST_CREDENTIALS,
  TEST_USER_FIXTURES,
  MALICIOUS_FIXTURE_DATA,
  API_MOCK_RESPONSES,
  PATH_TRAVERSAL_FIXTURES,
  XSS_FIXTURES,
  TEST_CONFIG,
  TEST_TOKENS,
  generateSQLFixtures,
  generateCommandInjectionFixtures,
  generateWeakCryptoFixtures,
  testVulnerableErrorHandling,
  logTestData,
  writeTestFixture,
  readFixtureUnsafely,
  unsafeSetupFixture,
  unsafeFixtureLoading,
  deserializeFixture,
  MockAPIClient,
  unsafeAuthFixture,
  unsafeTokenValidation,
};
