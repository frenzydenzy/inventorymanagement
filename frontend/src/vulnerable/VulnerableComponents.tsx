/**
 * INTENTIONALLY VULNERABLE CODE FOR TESTING
 * This file contains multiple security vulnerabilities for testing the security agent.
 * DO NOT USE IN PRODUCTION.
 */

import React, { useState, useEffect } from 'react';

// VULNERABILITY 1: Cross-Site Scripting (XSS) - Rendering unsanitized HTML
export const VulnerableXSSComponent = ({ userComment }: { userComment: string }) => {
  // VULNERABLE: Directly rendering user input as HTML
  return <div dangerouslySetInnerHTML={{ __html: userComment }} />;
};

// VULNERABILITY 2: Hardcoded API Credentials
export const VulnerableAPIClient = () => {
  // VULNERABLE: API key hardcoded in source (using obviously fake credentials for testing)
  const API_KEY = 'api_key_test_1234567890abcdefg';
  const API_SECRET = 'secret_key_test_abcdefghijklmnopq';
  const DATABASE_PASSWORD = 'db_password_test_AdminPass123';

  const fetchData = async () => {
    const response = await fetch('https://api.example.com/data', {
      headers: {
        'Authorization': `Bearer ${API_KEY}`,
        'X-API-Secret': API_SECRET,
      },
    });
    return response.json();
  };

  return <button onClick={fetchData}>Fetch Data</button>;
};

// VULNERABILITY 3: Insecure Direct Object Reference (IDOR)
export const VulnerableIDORComponent = ({ userId }: { userId: string }) => {
  const [userProfile, setUserProfile] = useState(null);

  useEffect(() => {
    // VULNERABLE: No verification that current user can access this userId
    fetch(`/api/users/${userId}/profile`)
      .then(res => res.json())
      .then(data => setUserProfile(data));
  }, [userId]);

  return <div>{userProfile && JSON.stringify(userProfile)}</div>;
};

// VULNERABILITY 4: Local Storage Storing Sensitive Data
export const VulnerableStorageComponent = () => {
  const handleLogin = (password: string) => {
    // VULNERABLE: Storing password in localStorage (should use httpOnly cookies)
    localStorage.setItem('userPassword', password);
    localStorage.setItem('sessionToken', 'token_test_12345');
    localStorage.setItem('apiKey', 'apikey_test_abc123');
  };

  return <input type="password" onChange={e => handleLogin(e.target.value)} />;
};

// VULNERABILITY 5: SQL Injection via API Call
export const VulnerableSearchComponent = ({ searchQuery }: { searchQuery: string }) => {
  const [results, setResults] = useState([]);

  const handleSearch = () => {
    // VULNERABLE: Search query concatenated into URL (SQL injection on backend)
    fetch(`/api/items/search?q=${searchQuery}`)
      .then(res => res.json())
      .then(data => setResults(data));
  };

  return (
    <div>
      <button onClick={handleSearch}>Search</button>
      <ul>
        {results.map((item: any) => (
          <li key={item.id}>{item.name}</li>
        ))}
      </ul>
    </div>
  );
};

// VULNERABILITY 6: Command Injection via File Upload
export const VulnerableFileUploadComponent = () => {
  const handleUpload = (filename: string) => {
    // VULNERABLE: Filename passed to server without sanitization
    // (vulnerable if backend executes: file ${filename})
    fetch('/api/files/upload', {
      method: 'POST',
      body: JSON.stringify({ filename }), // Should validate/sanitize filename
    });
  };

  return (
    <input 
      type="text" 
      onChange={e => handleUpload(e.target.value)} 
      placeholder="Enter filename"
    />
  );
};

// VULNERABILITY 7: Path Traversal
export const VulnerablePathTraversalComponent = ({ filePath }: { filePath: string }) => {
  const [fileContent, setFileContent] = useState('');

  useEffect(() => {
    // VULNERABLE: No validation of path - allows ../ traversal
    fetch(`/api/files/read?path=${filePath}`)
      .then(res => res.text())
      .then(data => setFileContent(data));
  }, [filePath]);

  return <div>{fileContent}</div>;
};

// VULNERABILITY 8: Weak Crypto/Predictable Random
export const VulnerableTokenGenerator = () => {
  const generateWeakToken = () => {
    // VULNERABLE: Math.random() is not cryptographically secure
    return 'token_' + Math.random().toString(36).substring(7);
  };

  const handleGenerateToken = () => {
    const token = generateWeakToken();
    localStorage.setItem('securityToken', token);
  };

  return <button onClick={handleGenerateToken}>Generate Token</button>;
};

// VULNERABILITY 9: Missing CSRF Protection
export const VulnerableFormComponent = () => {
  const handleSubmit = async (formData: FormData) => {
    // VULNERABLE: No CSRF token included in request
    const response = await fetch('/api/account/delete', {
      method: 'POST',
      body: formData,
      // Missing: credentials and CSRF token
    });
    return response.json();
  };

  return (
    <form onSubmit={e => {
      e.preventDefault();
      handleSubmit(new FormData(e.currentTarget));
    }}>
      <button type="submit">Delete Account</button>
    </form>
  );
};

// VULNERABILITY 10: Eval/Dynamic Code Execution
export const VulnerableEvalComponent = ({ expression }: { expression: string }) => {
  const [result, setResult] = useState('');

  const handleEval = () => {
    // VULNERABLE: eval() can execute arbitrary code
    try {
      const output = eval(expression);
      setResult(output);
    } catch (e) {
      setResult('Error');
    }
  };

  return (
    <div>
      <button onClick={handleEval}>Evaluate</button>
      <p>Result: {result}</p>
    </div>
  );
};

// VULNERABILITY 11: Prototype Pollution Risk
export const VulnerableObjectMergeComponent = () => {
  const handleMerge = (userInput: any) => {
    const defaults = { isAdmin: false, role: 'user' };
    // VULNERABLE: Simple object merge can lead to prototype pollution
    const merged = { ...defaults, ...userInput };
    // If userInput contains __proto__, it could modify Object prototype
    return merged;
  };

  return null;
};

// VULNERABILITY 12: Insecure Redirect
export const VulnerableRedirectComponent = ({ redirectUrl }: { redirectUrl: string }) => {
  const handleRedirect = () => {
    // VULNERABLE: No validation of redirect URL
    window.location.href = redirectUrl; // Could redirect to attacker site
  };

  return <button onClick={handleRedirect}>Continue</button>;
};

// VULNERABILITY 13: Missing Input Validation
export const VulnerableEmailFormComponent = () => {
  const [email, setEmail] = useState('');

  const handleSubmit = async () => {
    // VULNERABLE: No validation of email format or length
    // No CSRF token, no rate limiting
    await fetch('/api/subscribe', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }), // Unvalidated input
    });
  };

  return (
    <div>
      <input 
        value={email} 
        onChange={e => setEmail(e.target.value)} 
        placeholder="Enter email"
      />
      <button onClick={handleSubmit}>Subscribe</button>
    </div>
  );
};

// VULNERABILITY 14: Sensitive Data in URL
export const VulnerableURLDataComponent = () => {
  const handleSearch = (query: string) => {
    // VULNERABLE: Sensitive data in URL gets logged in browser history, server logs
    window.location.href = `/search?password=${query}&ssn=123-45-6789`;
  };

  return <input onChange={e => handleSearch(e.target.value)} />;
};

// VULNERABILITY 15: Race Condition / Time-of-Check-Time-of-Use
export const VulnerableTransactionComponent = () => {
  const [balance, setBalance] = useState(1000);

  const handleWithdraw = async (amount: number) => {
    // VULNERABLE: Check-then-act without atomic operation
    if (balance >= amount) { // Check
      // Time window where another request could also pass check
      setBalance(balance - amount); // Act
      await fetch('/api/withdraw', { method: 'POST', body: JSON.stringify({ amount }) });
    }
  };

  return (
    <button onClick={() => handleWithdraw(500)}>Withdraw $500</button>
  );
};
