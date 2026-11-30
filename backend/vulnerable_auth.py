"""
INTENTIONALLY VULNERABLE CODE FOR TESTING
This file contains multiple security vulnerabilities for testing the security agent.
DO NOT USE IN PRODUCTION.
"""

import sqlite3
import pickle
import subprocess
import os
import ast
from flask import request, session

# VULNERABILITY 1: SQL Injection
def get_user_by_email_vulnerable(email):
    """SQL Injection vulnerability - user input directly concatenated into query"""
    db = sqlite3.connect(':memory:')
    cursor = db.cursor()
    # VULNERABLE: Email parameter is not parameterized
    query = f"SELECT * FROM users WHERE email = '{email}'"
    cursor.execute(query)
    return cursor.fetchall()


# VULNERABILITY 2: Command Injection
def process_file_vulnerable(filename):
    """Command injection vulnerability - user input passed to shell command"""
    # VULNERABLE: filename is not sanitized
    command = f"file {filename}"
    result = subprocess.run(command, shell=True, capture_output=True)
    return result.stdout.decode()


# VULNERABILITY 3: Hardcoded Credentials/Secrets
def connect_to_database():
    """Hardcoded database credentials"""
    # VULNERABLE: Credentials hardcoded in source (using obviously fake credentials for testing)
    username = "admin_test"
    password = os.environ.get("DB_PASSWORD", "")
    db_host = "localhost_test.example.com"
    api_key = os.environ.get("API_KEY", "")
    
    return f"postgresql://{username}:{password}@{db_host}/inventory"


# VULNERABILITY 4: Unsafe Deserialization
def load_user_data_vulnerable(data):
    """Unsafe pickle deserialization - arbitrary code execution"""
    # VULNERABLE: pickle.loads() can execute arbitrary code
    return pickle.loads(data)


# VULNERABILITY 5: Weak Password Hashing
def hash_password_vulnerable(password):
    """Uses weak hashing algorithm"""
    import hashlib
    # VULNERABLE: MD5 is cryptographically broken
    return hashlib.md5(password.encode()).hexdigest()


# VULNERABILITY 6: Path Traversal
def read_file_vulnerable(filename):
    """Path traversal vulnerability"""
    # VULNERABLE: No validation of path
    with open(f"/app/uploads/{filename}", "r") as f:
        return f.read()


# VULNERABILITY 7: Cross-Site Scripting (XSS) in template
def get_user_input_xss_vulnerable():
    """Renders unsanitized user input"""
    user_input = request.args.get('comment')
    # VULNERABLE: User input rendered without escaping
    return f"<div>User comment: {user_input}</div>"


# VULNERABILITY 8: Broken Access Control
def get_user_profile_vulnerable(user_id):
    """Missing authorization check"""
    # VULNERABLE: No check if current user has permission to access this user's data
    db = sqlite3.connect(':memory:')
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cursor.fetchone()


# VULNERABILITY 9: LDAP Injection
def authenticate_ldap_vulnerable(username, password):
    """LDAP injection vulnerability"""
    import ldap
    # VULNERABLE: Username and password not properly escaped
    dn = f"uid={username},ou=users,dc=example,dc=com"
    try:
        # Attempting to bind with unsanitized credentials
        conn = ldap.initialize("ldap://ldap.example.com")
        conn.simple_bind_s(dn, password)
        return True
    except:
        return False


# VULNERABILITY 10: Insecure Random Number Generation
def generate_session_token_vulnerable():
    """Uses weak random for security-critical value"""
    import random
    import string
    # VULNERABLE: random module is not cryptographically secure
    token = ''.join(random.choice(string.ascii_letters) for _ in range(32))
    return token


# VULNERABILITY 11: Insufficient Logging of Security Events
def login_attempt_vulnerable(username, password):
    """Missing security event logging"""
    # VULNERABLE: No logging of failed authentication attempts
    if verify_credentials(username, password):
        session['user'] = username
        return True
    return False


# VULNERABILITY 12: Use of Dangerous Function
def execute_code_vulnerable(code_string):
    """Parsing user input as a literal (no code execution)"""
    # VULNERABLE: eval() can execute arbitrary code
    result = ast.literal_eval(code_string)
    return result


def verify_credentials(username, password):
    """Dummy implementation"""
    return username == "admin" and password == "password"
