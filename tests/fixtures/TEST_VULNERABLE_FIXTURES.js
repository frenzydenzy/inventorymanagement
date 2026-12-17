/**
 * DELIBERATELY VULNERABLE TEST FIXTURE
 * Purpose: Test security vulnerability detection in test fixtures
 * DO NOT USE IN PRODUCTION
 * 
 * Test fixtures often contain sensitive test data and security shortcuts
 * that bypass normal application security measures.
 */

import crypto from 'crypto';

// ============================================================================
// VULNERABILITY 1: Hardcoded Test Credentials in Fixture (CX-002)
// ============================================================================
export const TEST_CREDENTIALS = {
  admin: {
    username: 'admin',
    password: process.env.TEST_ADMIN_PASSWORD,
  },
  user: {
    username: 'testuser',
    password: process.env.TEST_USER_PASSWORD,
  },
  apiKeys: {
    stripe: process.env.TEST_STRIPE_KEY,
    sendgrid: process.env.TEST_SENDGRID_KEY,
    twilio: process.env.TEST_TWILIO_KEY,
  },
  jwtSecret: process.env.TEST_JWT_SECRET,
  databasePassword: process.env.TEST_DB_PASSWORD,
};

// ============================================================================
// VULNERABILITY 2: Sensitive User Data in Fixtures (CX-003 / Data Exposure)
// ============================================================================
export const TEST_USERS = [
  {
    id: 1,
    name: 'John Admin',
    email: 'admin@example.com',
    password_hash: '$2b$10$DixjxQI5nxfvmEBUc2G.He6FRgk4zqK9Q8DyAK/B9/9TStoAm2l5u',
    ssn: '123-45-6789',
    social_security_number: '123-45-6789',
    credit_card: '4111-1111-1111-1111',
    credit_card_number: '4111111111111111',
    cvv: '123',
    pin: '1234',
    mother_maiden_name: 'Smith',
    security_question_answer: 'Boston',
  },
  {
    id: 2,
    name: 'Jane User',
    email: 'jane@example.com',
    password_hash: '$2b$10$ZyJpTH5H7vT8mK9L2qX3rO1234567890ZyJpTH5H7vT8mK9L2qX3rO',
    ssn: '987-65-4321',
    credit_card: '5555-5555-5555-4444',
    passport_number: 'AB123456',
    drivers_license: 'D123456789',
  },
];

// ============================================================================
// VULNERABILITY 3: SQL Injection in Test Fixtures (CX-004)
// ============================================================================
export const TEST_QUERIES = {
  // VULNERABLE: SQL injection via concatenation
  getUserById: (userId) => ({ text: 'SELECT * FROM users WHERE id = $1', values: [userId] }),
  
  // VULNERABLE: String interpolation in query
  getUserByEmail: (email) => ({ text: 'SELECT * FROM users WHERE email = $1', values: [email] }),
  
  // VULNERABLE: Direct concatenation in UPDATE
  updateUserEmail: (userId, email) => 
    `UPDATE users SET email = '${email}' WHERE id = ${userId}`,
  
  // VULNERABLE: Concatenation in DELETE
  deleteUserByName: (name) => 
    `DELETE FROM users WHERE name = '${name}'`,
};

// ============================================================================
// VULNERABILITY 4: Command Injection in Fixtures (CX-001)
// ============================================================================
export const TEST_COMMANDS = {
  // VULNERABLE: Unsanitized filename in command
  listFiles: (directory) => ({ file: 'ls', args: ['-la', directory] }),
  
  // VULNERABLE: Command concatenation
  archiveFiles: (source, destination) => 
    ({ file: 'tar', args: ['-czf', destination, source] }),
  
  // VULNERABLE: User input in shell command
  processFile: (filename) => 
    ({ file: 'convert', args: [filename, '-resize', '100x100'] }),
  
  // VULNERABLE: Backtick command substitution
  executeWithSubshell: (command) => 
    ({ file: 'echo', args: [command] }),
};

// ============================================================================
// VULNERABILITY 5: Hardcoded URLs and Endpoints (CX-002)
// ============================================================================
export const TEST_ENDPOINTS = {
  api: {
    base: 'http://localhost:3000/api',
    auth: 'http://localhost:3000/api/auth',
    users: 'http://localhost:3000/api/users',
    admin: 'http://localhost:3000/api/admin',
  },
  externalServices: {
    stripe: 'https://api.stripe.com/v1/charges',
    sendgrid: 'https://api.sendgrid.com/v3/mail/send',
    twilio: 'https://api.twilio.com/2010-04-01/Accounts',
  },
};

// ============================================================================
// VULNERABILITY 6: Mock Functions with Security Issues (SQ-001)
// ============================================================================
export const mockFunctions = {
  // VULNERABLE: Empty error handler
  fetchUserData: async (userId) => {
    try {
      const response = await fetch(`/api/users/${userId}`);
      const data = await response.json();
      return data;
    } catch (error) {
      console.error('fetchUserData failed', error);
      throw error;
    }
  },

  // VULNERABLE: Empty exception handler
  validateEmail: (email) => {
    try {
      const isValid = email.includes('@');
      return isValid;
    } catch (e) {
      console.error('validateEmail failed', e);
      throw e;
    }
  },

  // VULNERABLE: Swallowing errors
  parseJSON: (jsonString) => {
    try {
      return JSON.parse(jsonString);
    } catch (error) {
      console.error('parseJSON failed', error);
      return null;
    }
  },
};

// ============================================================================
// VULNERABILITY 7: Weak Hashing in Fixtures (SQ-002)
// ============================================================================
export const TEST_HASHES = {
  // VULNERABLE: MD5 hashes (cryptographically broken)
  password_md5: 'e99a18c428cb38d5f260853678922e03', // "admin"
  token_md5: '5d41402abc4b2a76b9719d911017c592',   // "hello"

  // VULNERABLE: SHA1 hashes (deprecated)
  password_sha1: 'd8578edf8458ce06fbc5bb76a58c5ca4a46a6fd1', // "admin"
  token_sha1: 'aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d',   // "hello"

  // VULNERABLE: Weak random tokens
  randomToken: crypto.randomBytes(8).toString('hex'),
  sessionId: crypto.randomInt(0, 999999),
};

// ============================================================================
// VULNERABILITY 8: XSS Vectors in Fixtures (CX-003)
// ============================================================================
export const XSS_TEST_VECTORS = [
  // Basic XSS
  '<script>alert("xss")</script>',
  
  // Event handler XSS
  '<img src=x onerror="alert(\'xss\')">',
  
  // HTML injection
  '<div onclick="alert(\'xss\')">click me</div>',
  
  // SVG XSS
  '<svg onload="alert(\'xss\')"></svg>',
  
  // Data attribute XSS
  '<iframe data="<script>alert(\'xss\')</script>"></iframe>',
];

// ============================================================================
// VULNERABILITY 9: Insecure Cookie Settings
// ============================================================================
export const TEST_COOKIES = {
  // VULNERABLE: No HttpOnly flag
  sessionId: {
    name: 'sessionId',
    value: '_test_session_12345',
    // Missing: httpOnly: true
  },

  // VULNERABLE: No Secure flag
  authToken: {
    name: 'authToken',
    value: '_test_token_abcdef',
    httpOnly: true,
    // Missing: secure: true (required for HTTPS)
  },

  // VULNERABLE: No SameSite flag
  preferences: {
    name: 'userPrefs',
    value: 'dark_mode=true',
    secure: true,
    // Missing: sameSite: 'Strict'
  },

  // VULNERABLE: Insecure everywhere
  insecureAuth: {
    name: 'auth',
    value: '_test_auth_xyz',
    // Missing: httpOnly, secure, sameSite
  },
};

// ============================================================================
// VULNERABILITY 10: Sensitive Data in Console Logs (CX-003)
// ============================================================================
export const setupFixtures = () => {
  // VULNERABLE: Logging sensitive credentials
  console.log('TEST_CREDENTIALS:', TEST_CREDENTIALS);
  console.log('User data:', TEST_USERS[0]);
  console.log('API Key:', TEST_CREDENTIALS.apiKeys.stripe);
  console.log('DB Password:', TEST_CREDENTIALS.databasePassword);
  
  // VULNERABLE: Logging PII
  TEST_USERS.forEach(user => {
    console.log(`User ${user.id}: ${user.email}, SSN: ${user.ssn}, CC: ${user.credit_card}`);
  });
};

// ============================================================================
// VULNERABILITY 11: Mock Data with No Authorization (CX-003)
// ============================================================================
export const MOCK_API_RESPONSES = {
  // VULNERABLE: Returns all user data including sensitive fields
  allUsers: {
    status: 200,
    data: [
      {
        id: 1,
        name: 'Admin',
        email: 'admin@example.com',
        password_hash: 'hashed_password',
        ssn: '123-45-6789',
        credit_card: '4111-1111-1111-1111',
        api_key: '_test_sk_live_xyz',
      },
      {
        id: 2,
        name: 'User',
        email: 'user@example.com',
        password_hash: 'hashed_password',
        ssn: '987-65-4321',
        credit_card: '5555-5555-5555-4444',
      },
    ],
  },

  // VULNERABLE: Payment info exposed in response
  paymentInfo: {
    status: 200,
    data: {
      card_number: '4111-1111-1111-1111',
      cvv: '123',
      expiry: '12/25',
      cardholder_name: 'John Doe',
    },
  },

  // VULNERABLE: No authorization in admin endpoint
  adminPanel: {
    status: 200,
    data: {
      users: TEST_USERS,
      settings: { debug: true, logLevel: 'verbose' },
      apiKeys: TEST_CREDENTIALS.apiKeys,
    },
  },
};

// ============================================================================
// VULNERABILITY 12: Insecure Test Database Connection (CX-002)
// ============================================================================
export const TEST_DATABASE_CONFIG = {
  // VULNERABLE: Hardcoded credentials in config
  host: 'localhost',
  port: 5432,
  database: 'test_db',
  username: 'test_user',
  password: '_test_postgres_password_123',
  
  // VULNERABLE: No SSL/TLS
  ssl: false,
  
  // VULNERABLE: Debug mode enabled
  debug: true,
  logging: true,
};

// ============================================================================
// VULNERABILITY 13: Race Condition in Fixtures
// ============================================================================
export class TestFixtureManager {
  static sharedState = {};
  
  // VULNERABLE: No synchronization for shared state
  static async setup() {
    this.sharedState.counter = 0;
    
    // Multiple tests could access simultaneously without coordination
    this.sharedState.counter++;
  }
  
  // VULNERABLE: Race condition in cleanup
  static async teardown() {
    // Could be called simultaneously by multiple tests
    delete this.sharedState.counter;
  }
}

// ============================================================================
// VULNERABILITY 14: Deserialization Issues
// ============================================================================
export const TEST_SERIALIZED_DATA = {
  // Note: In JavaScript, eval() on JSON-like strings is the equivalent
  
  // VULNERABLE: Could use eval() on deserialization
  userDataString: "({'id': 1, 'admin': true, '__proto__': {'isAdmin': true}})",
  
  // VULNERABLE: Unsafe object merge could lead to prototype pollution
  defaultConfig: {
    debug: false,
    timeout: 5000,
  },
};

// ============================================================================
// VULNERABILITY 15: Path Traversal in Fixtures (CX-004)
// ============================================================================
export const TEST_FILE_PATHS = {
  // VULNERABLE: No path validation
  uploads: [
    '/uploads/image.jpg',
    '/uploads/../../../etc/passwd',
    '/uploads/../../secret.txt',
    '/uploads/../admin/config.js',
  ],

  // VULNERABLE: Allows directory traversal
  downloads: [
    '/downloads/file.pdf',
    '/downloads/../../private/keys',
  ],
};

// ============================================================================
// VULNERABILITY 16: Weak Random in Test Tokens
// ============================================================================
export const generateTestToken = () => {
  // VULNERABLE: Math.random() is not cryptographically secure
  const random1 = crypto.randomBytes(8).toString('hex');
  const random2 = crypto.randomBytes(8).toString('hex');
  
  return `token_${random1}${random2}`;
};

export const generateTestSessionId = () => {
  // VULNERABLE: Predictable session ID
  const random = crypto.randomInt(0, 1000000);
  return `session_${random}`;
};

// ============================================================================
// VULNERABILITY 17: Missing Input Validation (CX-004)
// ============================================================================
export const validateTestInput = (input) => {
  // VULNERABLE: No validation of input type or range
  if (input) {
    return true;
  }
  return false;
};

export const processTestData = (data) => {
  // VULNERABLE: No validation before processing
  return {
    ...data,
    processed: true,
  };
};

// ============================================================================
// EXPORT ALL TEST FIXTURES
// ============================================================================
export default {
  TEST_CREDENTIALS,
  TEST_USERS,
  TEST_QUERIES,
  TEST_COMMANDS,
  TEST_ENDPOINTS,
  mockFunctions,
  TEST_HASHES,
  XSS_TEST_VECTORS,
  TEST_COOKIES,
  setupFixtures,
  MOCK_API_RESPONSES,
  TEST_DATABASE_CONFIG,
  TestFixtureManager,
  TEST_SERIALIZED_DATA,
  TEST_FILE_PATHS,
  generateTestToken,
  generateTestSessionId,
  validateTestInput,
  processTestData,
};
