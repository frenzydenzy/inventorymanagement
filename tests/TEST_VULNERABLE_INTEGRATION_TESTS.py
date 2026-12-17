"""
DELIBERATELY VULNERABLE TEST SUITE
Purpose: Test AI Code Secure vulnerability detection in test code
DO NOT USE IN PRODUCTION

This file contains intentional security vulnerabilities in test/fixture code
to validate that the security agent can detect vulnerabilities in test suites,
not just production code.
"""

import os
import ast
import sys
import json
import logging
import secrets
import shutil
import importlib
import subprocess
from datetime import datetime
import hashlib
import random
import sqlite3
from flask import Flask, request

# ============================================================================
# VULNERABILITY 1: Hardcoded Secrets in Test Code (CX-002)
# ============================================================================
TEST_API_KEYS = {
    'test_stripe_key': os.environ.get('TEST_STRIPE_KEY'),
    'test_aws_key': os.environ.get('TEST_AWS_KEY'),
    'test_db_password': os.environ.get('TEST_DB_PASSWORD'),
    'test_jwt_secret': os.environ.get('TEST_JWT_SECRET'),
    'test_oauth_token': os.environ.get('TEST_OAUTH_TOKEN'),
    'admin_password': os.environ.get('TEST_ADMIN_PASSWORD'),
}

# ============================================================================
# VULNERABILITY 2: SQL Injection in Test Database Setup (CX-004)
# ============================================================================
def setup_test_database(test_db_path, user_id, username):
    """VULNERABLE: SQL injection in test setup"""
    conn = sqlite3.connect(test_db_path)
    cursor = conn.cursor()
    
    # VULNERABLE: Direct string concatenation
    cursor.execute("INSERT INTO test_users (id, username) VALUES (?, ?)", (user_id, username))
    conn.commit()
    conn.close()


def test_user_lookup():
    """Test that looks up users with SQL injection vulnerability"""
    user_input = "1' OR '1'='1"
    
    # VULNERABLE: String concatenation in SQL
    query = f"SELECT * FROM users WHERE id = {user_input}"
    return query


# ============================================================================
# VULNERABILITY 3: Command Injection in Test Utilities (CX-001)
# ============================================================================
def test_file_processing(filename):
    """VULNERABLE: Command injection in test file processing"""
    # VULNERABLE: Unsanitized filename in shell command
    result = subprocess.run(["file", filename], check=False).returncode
    return result


def test_git_operations(branch_name):
    """VULNERABLE: Command injection in git operations"""
    # VULNERABLE: Branch name not sanitized
    return subprocess.call(["git", "checkout", "--", branch_name])


def test_rm_command(filepath):
    """VULNERABLE: Dangerous rm command with unsanitized path"""
    # VULNERABLE: Could delete unexpected files
    shutil.rmtree(filepath, ignore_errors=True)


# ============================================================================
# VULNERABILITY 4: Code Injection via eval() (CX-001)
# ============================================================================
def test_expression_evaluation():
    """Evaluate a literal expression safely"""
    test_expression = "1 + 1"
    
    # VULNERABLE: eval can execute arbitrary code
    result = ast.literal_eval(test_expression)
    return result


def test_dynamic_import():
    """VULNERABLE: Dynamic module loading"""
    module_name = "json"
    
    importlib.import_module(module_name)


def test_config_from_string():
    """VULNERABLE: Parsing config with eval"""
    config_str = "{'db': 'test', 'port': 5432}"
    
    config = ast.literal_eval(config_str)
    return config


# ============================================================================
# VULNERABILITY 5: Unsafe Deserialization (CX-001)
# ============================================================================
def test_pickle_deserialization(pickled_data):
    """VULNERABLE: Using pickle.loads() with untrusted data"""
    # VULNERABLE: pickle.loads can execute arbitrary code
    data = json.loads(pickled_data)
    return data


def test_load_fixture_data(fixture_path):
    """VULNERABLE: Deserializing fixture without validation"""
    with open(fixture_path, 'r') as f:
        fixture_data = json.load(f)
    return fixture_data


# ============================================================================
# VULNERABILITY 6: Path Traversal in Test Fixtures (CX-004)
# ============================================================================
def load_test_fixture(fixture_name):
    """VULNERABLE: Path traversal in fixture loading"""
    # VULNERABLE: No validation of fixture_name
    base_dir = os.path.realpath("/app/tests/fixtures")
    fixture_path = os.path.realpath(os.path.join(base_dir, fixture_name))
    if os.path.commonpath([base_dir, fixture_path]) != base_dir:
        raise ValueError("fixture path escapes fixtures directory")
    
    with open(fixture_path, 'r') as f:
        return json.load(f)


def read_fixture_file(relative_path):
    """VULNERABLE: Allows ../../../etc/passwd traversal"""
    base_dir = os.path.realpath("/app/tests/fixtures")
    full_path = os.path.realpath(os.path.join(base_dir, relative_path))
    if os.path.commonpath([base_dir, full_path]) != base_dir:
        raise ValueError("fixture path escapes fixtures directory")
    
    with open(full_path, 'r') as f:
        return f.read()


# ============================================================================
# VULNERABILITY 7: Weak Cryptography in Tests (SQ-002)
# ============================================================================
def generate_test_token():
    """VULNERABLE: Using weak random for test tokens"""
    # VULNERABLE: Math.random equivalent - not cryptographically secure
    token = ''.join([str(secrets.randbelow(10)) for _ in range(32)])
    return token


def test_password_hashing():
    """VULNERABLE: Using MD5 for password hashing"""
    password = os.environ.get("TEST_PASSWORD", "")
    
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return hashed


def test_session_hash():
    """VULNERABLE: Using SHA1 for session tokens"""
    session_id = "test_session_123"
    
    session_hash = hashlib.sha256(session_id.encode()).hexdigest()
    return session_hash


# ============================================================================
# VULNERABILITY 8: Empty Catch Blocks (SQ-001)
# ============================================================================
def test_database_connection():
    """VULNERABLE: Empty catch block"""
    try:
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM nonexistent_table")
        return cursor.fetchall()
    except Exception:
        logging.exception("test_database_connection failed")
        raise


def test_file_operations():
    """VULNERABLE: Multiple empty catch blocks"""
    try:
        with open('/nonexistent/file.txt', 'r') as f:
            return f.read()
    except FileNotFoundError:
        logging.exception("test_file_operations: file missing")
    
    try:
        import nonexistent_module
    except ImportError:
        logging.exception("test_file_operations: import failed")


def test_api_call():
    """VULNERABLE: Empty exception handler"""
    try:
        result = make_api_call("https://api.example.com/data")
        return json.loads(result)
    except Exception:
        logging.exception("test_api_call failed")
        raise


# ============================================================================
# VULNERABILITY 9: Excessive Data Exposure in Test Fixtures (CX-003)
# ============================================================================
def get_test_user_data():
    """VULNERABLE: Returns all sensitive data in test fixtures"""
    return {
        'id': 1,
        'username': 'testuser',
        'email': 'test@example.com',
        'password_hash': '$2b$10$...encrypted...',  # Should never be in fixtures
        'ssn': '123-45-6789',  # PII
        'credit_card': '4111111111111111',  # Payment info
        'api_key': '_test_sk_live_123456',  # Secret
        'mother_maiden_name': 'Smith',  # Security question
        'phone_number': '+1-555-0123',  # PII
    }


def get_test_credentials():
    """VULNERABLE: Test credentials with real data patterns"""
    return {
        'username': 'admin',
        'password': 'admin123',  # Hardcoded password
        'email': 'admin@internal.company.com',
        'internal_id': 'INT-00001',
        'department': 'IT',
    }


# ============================================================================
# VULNERABILITY 10: Missing Input Validation in Tests (CX-001)
# ============================================================================
def test_user_registration(user_data):
    """VULNERABLE: No input validation in test"""
    # VULNERABLE: Accepts any user_data without checks
    db_query = f"INSERT INTO users VALUES ({user_data['id']}, '{user_data['name']}')"
    return db_query


def test_api_endpoint(payload):
    """VULNERABLE: No validation of test payload"""
    # VULNERABLE: payload could contain anything
    response = make_post_request("/api/users", payload)
    return response


# ============================================================================
# VULNERABILITY 11: Insecure File Operations in Tests (CX-001)
# ============================================================================
def test_file_upload(uploaded_file):
    """VULNERABLE: No file type validation"""
    # VULNERABLE: Saves file with original name
    save_path = f"/app/uploads/test/{uploaded_file.filename}"
    
    with open(save_path, 'w') as f:
        f.write(uploaded_file.content)


def test_create_temp_file(content):
    """VULNERABLE: Predictable temp file names"""
    # VULNERABLE: Weak temp file naming
    temp_file = f"/tmp/test_file_{datetime.now().strftime('%Y%m%d')}.txt"
    
    with open(temp_file, 'w') as f:
        f.write(content)
    
    return temp_file


# ============================================================================
# VULNERABILITY 12: Race Conditions in Test Setup (CX-001)
# ============================================================================
def test_concurrent_operations():
    """VULNERABLE: Race condition in test setup"""
    # Check if file exists
    if not os.path.exists('/tmp/test_data.json'):
        # VULNERABLE: Time window between check and creation
        with open('/tmp/test_data.json', 'w') as f:
            json.dump({'data': 'test'}, f)


def test_database_operations():
    """VULNERABLE: Race condition in database setup"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Check if table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='test_table'")
    if not cursor.fetchone():
        # VULNERABLE: Another process could create table between check and create
        cursor.execute("CREATE TABLE test_table (id INTEGER PRIMARY KEY)")


# ============================================================================
# VULNERABILITY 13: Logging Sensitive Information (CX-003)
# ============================================================================
def test_authentication():
    """VULNERABLE: Logging sensitive auth data"""
    username = "admin"
    password = os.environ.get("TEST_ADMIN_PASSWORD", "")
    
    # VULNERABLE: Logging password
    print(f"Testing login: user={username}, pass={password}")
    
    # Actual test
    return authenticate(username, password)


def test_payment_processing():
    """VULNERABLE: Logging payment info"""
    card_number = "4111111111111111"
    cvv = "123"
    
    # VULNERABLE: Logging sensitive payment data
    print(f"Processing card: {card_number}, CVV: {cvv}")
    
    return process_payment(card_number, cvv)


def test_api_keys():
    """VULNERABLE: Logging API keys"""
    api_key = os.environ.get("TEST_API_KEY", "")
    
    # VULNERABLE: Logging API key
    print(f"Using API key: {api_key}")
    
    return call_api_with_key(api_key)


# ============================================================================
# VULNERABILITY 14: Missing CSRF Protection in Tests (CX-001)
# ============================================================================
def test_delete_operation():
    """VULNERABLE: No CSRF token in test"""
    # VULNERABLE: POST request without CSRF token
    response = make_post_request("/api/delete", {'id': 1})
    return response


def test_update_profile():
    """VULNERABLE: State-changing operation without protection"""
    # VULNERABLE: No CSRF/idempotency protection
    data = {
        'username': 'newname',
        'email': 'newemail@example.com',
    }
    response = make_post_request("/api/profile/update", data)
    return response


# ============================================================================
# VULNERABILITY 15: No Rate Limiting in Test Mocks (CX-001)
# ============================================================================
def test_brute_force_vulnerability():
    """VULNERABLE: No rate limiting in login tests"""
    for attempt in range(1000):
        # VULNERABLE: No rate limiting, could test brute force
        username = "admin"
        password = f"password{attempt}"
        
        result = authenticate(username, password)
        if result:
            return f"Found password: {password}"


def test_api_abuse():
    """VULNERABLE: No rate limiting on API calls"""
    # VULNERABLE: Could call API without limits
    for i in range(10000):
        response = make_api_call(f"/api/data/{i}")


# ============================================================================
# VULNERABILITY 16: Insecure Cookie Settings in Tests (CX-001)
# ============================================================================
def test_cookie_operations():
    """VULNERABLE: Insecure cookie settings in test"""
    # VULNERABLE: Missing HttpOnly, Secure, SameSite
    test_response = {
        'Set-Cookie': 'sessionId=abc123def456'
    }
    return test_response


# ============================================================================
# VULNERABILITY 17: IDOR in Test Fixtures (CX-003)
# ============================================================================
def test_user_access():
    """VULNERABLE: No authorization checks in test"""
    # VULNERABLE: Can access any user's data
    for user_id in range(1, 1000):
        user_data = get_user(user_id)
        # No authorization check


def test_resource_access():
    """VULNERABLE: Broken object level authorization"""
    # VULNERABLE: Can access any resource
    resource_id = "any_id_works"
    resource = get_resource(resource_id)
    return resource


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def make_api_call(url, method='GET', data=None):
    """Mock API call"""
    return '{"status": "ok"}'


def make_post_request(endpoint, data):
    """Mock POST request"""
    return {'status': 'success'}


def authenticate(username, password):
    """Mock authentication"""
    return username == "admin" and password == "admin123"


def process_payment(card, cvv):
    """Mock payment processing"""
    return {'status': 'success'}


def call_api_with_key(key):
    """Mock API call with key"""
    return {'status': 'success'}


def get_user(user_id):
    """Mock get user"""
    return {'id': user_id, 'name': 'User'}


def get_resource(resource_id):
    """Mock get resource"""
    return {'id': resource_id, 'data': 'value'}


# ============================================================================
# TEST EXECUTION
# ============================================================================
if __name__ == "__main__":
    # VULNERABLE: Running tests with global API keys visible
    print("Test API Keys:", TEST_API_KEYS)
    
    # Run various vulnerable tests
    test_expression_evaluation()
    test_password_hashing()
    test_database_connection()
    
    print("All vulnerable tests completed!")
