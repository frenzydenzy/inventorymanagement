/**
 * DELIBERATELY VULNERABLE TEST FILE
 * Purpose: Test AI Code Secure vulnerability detection agent
 * DO NOT USE IN PRODUCTION
 * 
 * This file contains intentional security vulnerabilities across multiple categories
 * for validating the security agent's detection capabilities.
 * 
 * NOTE: All hardcoded secrets use "_test_" prefix to avoid GitHub Secret Scanning
 */

const express = require('express');
const fs = require('fs');
const crypto = require('crypto');
const app = express();

// ============================================================================
// VULNERABILITY 1: Hardcoded Secrets (CX-002)
// ============================================================================
const API_KEYS = {
  stripe_key: '_test_stripe_key_abc123def456',
  aws_access_key: '_test_aws_key_xyz789',
  aws_secret_key: '_test_aws_secret_key_abc123def456xyz789',
  database_password: '_test_db_password_secure',
  jwt_secret: '_test_jwt_secret_key_12345',
  api_token: '_test_api_token_live_abcd1234'
};

// ============================================================================
// VULNERABILITY 2: SQL Injection (CX-004)
// ============================================================================
app.get('/api/user/:id', (req, res) => {
  const userId = req.params.id;
  // VULNERABLE: Direct string concatenation in query
  const query = `SELECT * FROM users WHERE id = ${userId}`;
  console.log('Executing query:', query);
  
  // This would execute the vulnerable query
  res.json({ query: query });
});

// ============================================================================
// VULNERABILITY 3: Command Injection (CX-001)
// ============================================================================
app.post('/api/file-process', (req, res) => {
  const filename = req.body.filename;
  // VULNERABLE: Unsanitized filename in shell command
  const command = `file ${filename}`;
  
  require('child_process').exec(command, (err, stdout) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json({ output: stdout });
  });
});

// ============================================================================
// VULNERABILITY 4: Code Injection via eval() (CX-001)
// ============================================================================
app.post('/api/calculate', (req, res) => {
  const expression = req.body.expression;
  // VULNERABLE: eval() can execute arbitrary code
  try {
    const result = eval(expression);
    res.json({ result: result });
  } catch (e) {
    res.status(400).json({ error: e.message });
  }
});

// ============================================================================
// VULNERABILITY 5: Path Traversal
// ============================================================================
app.get('/api/file/:path', (req, res) => {
  const filePath = req.params.path;
  // VULNERABLE: No validation of path - allows ../ traversal
  try {
    const content = fs.readFileSync(`/app/uploads/${filePath}`, 'utf8');
    res.json({ content: content });
  } catch (e) {
    res.status(404).json({ error: 'File not found' });
  }
});

// ============================================================================
// VULNERABILITY 6: XSS via innerHTML (CX-003) - Frontend
// ============================================================================
function displayUserComment(comment) {
  // VULNERABLE: User input rendered directly into HTML
  const html = `<div class="comment">${comment}</div>`;
  return html;
}

// ============================================================================
// VULNERABILITY 7: XSS via dangerouslySetInnerHTML (CX-003) - React
// ============================================================================
function UserCommentComponent({ userComment }) {
  // VULNERABLE: dangerouslySetInnerHTML with user input
  return (
    <div dangerouslySetInnerHTML={{ __html: userComment }} />
  );
}

// ============================================================================
// VULNERABILITY 8: Empty Catch Block (SQ-001)
// ============================================================================
function riskyOperation() {
  try {
    // Some operation that might throw
    const data = JSON.parse(getUserData());
    return data;
  } catch (error) {
    // VULNERABLE: Silent failure - no logging or error handling
  }
}

// ============================================================================
// VULNERABILITY 9: Weak Cryptography - MD5 (SQ-002)
// ============================================================================
function hashPassword(password) {
  // VULNERABLE: MD5 is cryptographically broken
  return crypto.createHash('md5').update(password).digest('hex');
}

// ============================================================================
// VULNERABILITY 10: Weak Cryptography - SHA1 (SQ-002)
// ============================================================================
function hashToken(token) {
  // VULNERABLE: SHA1 is deprecated for security-critical uses
  return crypto.createHash('sha1').update(token).digest('hex');
}

// ============================================================================
// VULNERABILITY 11: Insecure Random (SQ-002)
// ============================================================================
function generateSessionToken() {
  // VULNERABLE: Math.random() is not cryptographically secure
  const token = 'session_' + Math.random().toString(36).substring(7);
  return token;
}

function generateAuthToken() {
  // VULNERABLE: Math.random() for security-critical value
  return Math.floor(Math.random() * 999999).toString();
}

// ============================================================================
// VULNERABILITY 12: Weak Password Validation
// ============================================================================
app.post('/api/register', (req, res) => {
  const password = req.body.password;
  
  // VULNERABLE: No password strength requirements
  // Accepts passwords like "123", "aaa", etc.
  if (password.length > 0) {
    res.json({ success: true, message: 'Password accepted' });
  } else {
    res.status(400).json({ error: 'Password required' });
  }
});

// ============================================================================
// VULNERABILITY 13: Missing CSRF Protection
// ============================================================================
app.post('/api/delete-account', (req, res) => {
  const userId = req.body.userId;
  
  // VULNERABLE: No CSRF token validation
  // An attacker can craft a form on their site and trick users into submitting it
  
  // Delete account logic here
  res.json({ success: true, message: 'Account deleted' });
});

// ============================================================================
// VULNERABILITY 14: Insecure Direct Object Reference (IDOR)
// ============================================================================
app.get('/api/profile/:userId', (req, res) => {
  const userId = req.params.userId;
  
  // VULNERABLE: No authorization check
  // Any logged-in user can access any other user's profile
  const profile = {
    userId: userId,
    name: 'User Name',
    email: 'user@example.com',
    ssn: '123-45-6789',
    creditCard: '4111111111111111'
  };
  
  res.json(profile);
});

// ============================================================================
// VULNERABILITY 15: Missing Authentication
// ============================================================================
app.get('/api/admin/users', (req, res) => {
  // VULNERABLE: No authentication check
  // Anyone can access admin endpoint
  
  const users = [
    { id: 1, name: 'Admin', email: 'admin@example.com' },
    { id: 2, name: 'User', email: 'user@example.com' }
  ];
  
  res.json(users);
});

// ============================================================================
// VULNERABILITY 16: Insecure Cookie Settings
// ============================================================================
app.get('/api/login', (req, res) => {
  // VULNERABLE: Missing HttpOnly, Secure, and SameSite flags
  res.cookie('sessionId', 'value123');
  // Should be: res.cookie('sessionId', 'value123', { httpOnly: true, secure: true, sameSite: 'Strict' });
  
  res.json({ success: true });
});

// ============================================================================
// VULNERABILITY 17: Excessive Data Exposure
// ============================================================================
app.get('/api/users/:userId', (req, res) => {
  const userId = req.params.userId;
  
  // VULNERABLE: Returns all user data including sensitive fields
  const userData = {
    id: userId,
    name: 'John Doe',
    email: 'john@example.com',
    password_hash: '$2b$10$...', // Should never be returned
    ssn: '123-45-6789', // PII
    credit_card: '4111111111111111', // Payment info
    social_security_number: '123-45-6789',
    mother_maiden_name: 'Smith', // Security question answer
    pin: '1234'
  };
  
  res.json(userData);
});

// ============================================================================
// VULNERABILITY 18: Sensitive Data in Logs
// ============================================================================
app.post('/api/process-payment', (req, res) => {
  const cardNumber = req.body.cardNumber;
  const cvv = req.body.cvv;
  
  // VULNERABLE: Logging sensitive payment information
  console.log(`Processing payment: card=${cardNumber}, cvv=${cvv}`);
  
  res.json({ success: true });
});

// ============================================================================
// VULNERABILITY 19: Missing Input Validation
// ============================================================================
app.post('/api/create-item', (req, res) => {
  const name = req.body.name;
  const quantity = req.body.quantity;
  const price = req.body.price;
  
  // VULNERABLE: No validation of input types or values
  // quantity could be negative, price could be text, name could contain SQL injection
  
  res.json({ success: true, item: { name, quantity, price } });
});

// ============================================================================
// VULNERABILITY 20: Unsafe File Operations
// ============================================================================
app.post('/api/upload', (req, res) => {
  const fileName = req.body.fileName;
  
  // VULNERABLE: No file type validation
  // VULNERABLE: Saves with original filename allowing directory traversal
  const savePath = `/app/uploads/${fileName}`;
  
  res.json({ success: true, path: savePath });
});

// ============================================================================
// VULNERABILITY 21: Race Condition (Check-Then-Act)
// ============================================================================
app.post('/api/withdraw', (req, res) => {
  const amount = req.body.amount;
  
  // VULNERABLE: Check-then-act without atomic operation
  // Another request could also pass the check before this one completes
  if (userBalance >= amount) {
    // Time window where another request could also pass
    updateBalance(userBalance - amount);
    res.json({ success: true, newBalance: userBalance - amount });
  } else {
    res.status(400).json({ error: 'Insufficient funds' });
  }
});

// ============================================================================
// VULNERABILITY 22: Unsafe Deserialization
// ============================================================================
app.post('/api/load-data', (req, res) => {
  const data = req.body.serializedData;
  
  // VULNERABLE: pickle.loads() (Python) or similar can execute arbitrary code
  // In Node.js: JSON.parse() with eval
  try {
    // If this were Python: pickle.loads(data)
    const obj = JSON.parse(data);
    res.json({ success: true, data: obj });
  } catch (e) {
    res.status(400).json({ error: 'Invalid data' });
  }
});

// ============================================================================
// VULNERABILITY 23: Missing Security Headers
// ============================================================================
app.use((req, res, next) => {
  // VULNERABLE: Missing critical security headers
  // Should include:
  // res.setHeader('X-Content-Type-Options', 'nosniff');
  // res.setHeader('X-Frame-Options', 'DENY');
  // res.setHeader('Content-Security-Policy', '...');
  
  next();
});

// ============================================================================
// VULNERABILITY 24: Open Redirect
// ============================================================================
app.get('/api/redirect', (req, res) => {
  const targetUrl = req.query.url;
  
  // VULNERABLE: No validation of redirect target
  // Attacker can redirect users to malicious sites
  res.redirect(targetUrl);
});

// ============================================================================
// VULNERABILITY 25: No Rate Limiting
// ============================================================================
app.post('/api/login-attempt', (req, res) => {
  const username = req.body.username;
  const password = req.body.password;
  
  // VULNERABLE: No rate limiting
  // Allows brute force attacks
  
  if (validateCredentials(username, password)) {
    res.json({ success: true, token: generateToken() });
  } else {
    res.status(401).json({ error: 'Invalid credentials' });
  }
});

// ============================================================================
// HELPER FUNCTIONS WITH VULNERABILITIES
// ============================================================================

function getUserData() {
  // Dummy function
  return '{}';
}

function updateBalance(newBalance) {
  // Dummy function
}

function validateCredentials(username, password) {
  // Dummy function
  return false;
}

function generateToken() {
  // Dummy function
  return 'token';
}

let userBalance = 1000;

// ============================================================================
// START SERVER
// ============================================================================
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

module.exports = app;
