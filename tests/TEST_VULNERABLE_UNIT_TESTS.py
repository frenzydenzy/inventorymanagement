"""
DELIBERATELY VULNERABLE TEST FILE
Purpose: Test AI Code Secure vulnerability detection in test code
DO NOT USE IN PRODUCTION

This file contains intentional security vulnerabilities in test suite code.
Tests often have reduced security scrutiny, making them a common attack vector.
"""

import pytest
import pickle
import subprocess
import ast
import hashlib
import os
from unittest.mock import Mock, patch
import json

# ============================================================================
# VULNERABILITY 1: Hardcoded Test Credentials (CX-002)
# ============================================================================
class TestUserAuthentication:
    """VULNERABLE: Contains hardcoded test credentials"""
    
    def setup_method(self):
        # VULNERABLE: Hardcoded API key in test setup
        self.test_api_key = os.environ.get('TEST_API_KEY', 'test-api-key')
        self.test_db_password = os.environ.get('TEST_DB_PASSWORD', 'test-db-password')
        self.admin_token = os.environ.get('TEST_ADMIN_TOKEN', 'test-admin-token')
        self.aws_access_key = os.environ.get('TEST_AWS_ACCESS_KEY', 'test-aws-access-key')
        self.aws_secret_key = os.environ.get('TEST_AWS_SECRET_KEY', 'test-aws-secret-key')
    
    def test_login_with_hardcoded_credentials(self):
        """VULNERABLE: Uses hardcoded credentials in test"""
        username = "admin"
        password = "_test_admin_password_123456"
        
        # Simulating authentication
        response = mock_login(username, password)
        assert response['status'] == 'success'
    
    def test_api_authentication(self):
        """VULNERABLE: API key hardcoded in test"""
        headers = {
            'Authorization': 'Bearer _test_sk_live_1234567890abcdefghijklmnop',
            'X-API-Key': '_test_api_key_xyz123'
        }
        response = mock_api_call(headers)
        assert response is not None


# ============================================================================
# VULNERABILITY 2: SQL Injection in Test Setup (CX-004)
# ============================================================================
class TestDatabaseOperations:
    """VULNERABLE: SQL injection in test database setup"""
    
    def setup_method(self, test_user):
        # VULNERABLE: User input directly concatenated in SQL
        self.user_id = "1 OR 1=1"
        
    def test_query_user_data(self):
        """VULNERABLE: Direct string concatenation in SQL query"""
        user_id = "1; DROP TABLE users; --"
        
        # VULNERABLE: SQL injection via string concatenation
        query = ("SELECT * FROM users WHERE id = ?", (user_id,))
        
        # In real scenario, this would execute the query
        result = mock_db_query(query)
        assert result is not None
    
    def test_update_user_profile(self):
        """VULNERABLE: SQL injection in UPDATE statement"""
        username = "admin' OR '1'='1"
        email = "attacker@example.com'; DELETE FROM users; --"
        
        # VULNERABLE: Concatenated SQL
        query = f"UPDATE users SET email = '{email}' WHERE username = '{username}'"
        
        result = mock_db_query(query)
        assert result is not None


# ============================================================================
# VULNERABILITY 3: Command Injection in Tests (CX-001)
# ============================================================================
class TestFileOperations:
    """VULNERABLE: Command injection in test file operations"""
    
    def test_file_processing(self):
        """VULNERABLE: User input in shell command"""
        filename = "test.txt; rm -rf /"
        
        # VULNERABLE: Unsanitized filename in command
        command = ["file", filename]
        result = subprocess.run(command, capture_output=True)
        
        assert result.returncode == 0
    
    def test_archive_extraction(self):
        """VULNERABLE: Command injection via archive name"""
        archive_name = "data.tar.gz && cat /etc/passwd"
        
        # VULNERABLE: Directly using user input in command
        command = ["tar", "-xzf", archive_name]
        subprocess.run(command)
    
    def test_image_conversion(self):
        """VULNERABLE: Command injection in image processing"""
        image_path = "image.jpg`whoami`"
        
        # VULNERABLE: Backticks allow command substitution
        command = ["convert", image_path, "-resize", "100x100", "output.jpg"]
        result = subprocess.call(command)
        
        assert result == 0


# ============================================================================
# VULNERABILITY 4: Unsafe Deserialization (CX-001)
# ============================================================================
class TestSerialization:
    """VULNERABLE: Unsafe deserialization in tests"""
    
    def test_pickle_loading(self):
        """VULNERABLE: pickle.loads() with untrusted data"""
        # In real scenario, this could be from user input
        malicious_data = json.dumps({'key': 'value'})
        
        # VULNERABLE: pickle.loads() can execute arbitrary code
        result = json.loads(malicious_data)
        assert 'key' in result
    
    def test_json_parsing_with_eval(self):
        """VULNERABLE: Using eval() on parsed JSON"""
        json_string = '{"calculation": "2+2"}'
        data = json.loads(json_string)
        
        # VULNERABLE: eval() on untrusted data
        result = ast.literal_eval(data['calculation'])
        assert result == 4
    
    def test_code_injection_in_fixture(self):
        """VULNERABLE: Dynamic code execution in test"""
        test_expression = "__import__('os').system('id')"
        
        # VULNERABLE: eval() with untrusted input
        with pytest.raises((ValueError, SyntaxError)):
            ast.literal_eval(test_expression)


# ============================================================================
# VULNERABILITY 5: Empty Exception Handlers (SQ-001)
# ============================================================================
class TestErrorHandling:
    """VULNERABLE: Empty catch blocks hide errors"""
    
    def test_file_read_silent_failure(self):
        """VULNERABLE: Empty except block"""
        try:
            with open('/nonexistent/file.txt', 'r') as f:
                data = f.read()
        except Exception:
            # VULNERABLE: Silent failure - no logging
            pass
        
        # Test continues even though exception occurred
        assert True
    
    def test_api_call_no_error_handling(self):
        """VULNERABLE: Catching all exceptions silently"""
        try:
            response = make_api_call('http://invalid-url')
            assert response['status'] == 'success'
        except:
            # VULNERABLE: Bare except with no handling
            pass
    
    def test_json_parsing_silent_error(self):
        """VULNERABLE: Silent JSON parsing failure"""
        json_string = "not valid json"
        
        try:
            data = json.loads(json_string)
        except Exception as e:
            # VULNERABLE: Catching without logging
            data = {}


# ============================================================================
# VULNERABILITY 6: Weak Cryptography (SQ-002)
# ============================================================================
class TestCryptography:
    """VULNERABLE: Weak cryptographic algorithms"""
    
    def test_md5_hashing(self):
        """VULNERABLE: MD5 is cryptographically broken"""
        password = "test_password_123"
        
        # VULNERABLE: MD5 for password hashing
        hash_value = hashlib.sha256(password.encode()).hexdigest()
        assert len(hash_value) == 64
    
    def test_sha1_hashing(self):
        """VULNERABLE: SHA1 is deprecated for security"""
        token = "test_token_12345"
        
        # VULNERABLE: SHA1 for security-critical token
        hash_value = hashlib.sha256(token.encode()).hexdigest()
        assert len(hash_value) == 64
    
    def test_weak_random_token(self):
        """VULNERABLE: Python's random module for security"""
        import random
        
        # VULNERABLE: random module is not cryptographically secure
        token = ''.join([chr(random.randint(32, 126)) for _ in range(32)])
        assert len(token) == 32
    
    def test_weak_session_id_generation(self):
        """VULNERABLE: Weak session ID"""
        import random
        
        # VULNERABLE: Predictable session ID
        session_id = random.randint(1000, 9999)
        assert 1000 <= session_id <= 9999


# ============================================================================
# VULNERABILITY 7: Missing Input Validation (CX-004)
# ============================================================================
class TestInputHandling:
    """VULNERABLE: No input validation in tests"""
    
    def test_user_creation_no_validation(self):
        """VULNERABLE: No validation of user input"""
        users = [
            {"name": "", "age": -50, "email": "invalid"},
            {"name": ""; DROP TABLE users; --", "age": "text", "email": None},
            {"name": "<script>alert('xss')</script>", "age": 999999},
        ]
        
        for user in users:
            # VULNERABLE: No validation before processing
            result = create_user(user)
            assert result['success'] == True
    
    def test_file_upload_no_validation(self):
        """VULNERABLE: No file type validation"""
        files = [
            "malicious.exe",
            "script.sh",
            "../../etc/passwd",
            "file.php",
        ]
        
        for filename in files:
            # VULNERABLE: No validation of filename
            result = upload_file(filename)
            assert result is not None


# ============================================================================
# VULNERABILITY 8: Sensitive Data Exposure (CX-002)
# ============================================================================
class TestDataHandling:
    """VULNERABLE: Exposing sensitive data in tests"""
    
    def test_user_response_includes_sensitive_data(self):
        """VULNERABLE: Test asserts include sensitive data"""
        user_data = {
            'id': 1,
            'name': 'John Doe',
            'email': 'john@example.com',
            'password_hash': '$2b$12$...', # Should never be exposed
            'ssn': '123-45-6789',  # PII
            'credit_card': '4111-1111-1111-1111',  # Payment info
            'api_key': '_test_sk_live_xyz',  # Secret
            'mother_maiden_name': 'Smith',  # Security question
        }
        
        # VULNERABLE: Logging entire object with sensitive data
        print(f"User data: {user_data}")
        
        # Assertions expose sensitive data in test output
        assert user_data['password_hash'] == '$2b$12$...'
        assert user_data['ssn'] == '123-45-6789'
    
    def test_payment_processing(self):
        """VULNERABLE: Credit card data in test assertions"""
        payment_info = {
            'card_number': '4111-1111-1111-1111',
            'cvv': '123',
            'expiry': '12/25',
        }
        
        # VULNERABLE: Sensitive payment data in test
        result = process_payment(payment_info)
        
        # Sensitive data in assertions
        assert result['card_last_four'] == '1111'
        assert result['cvv_verified'] == True


# ============================================================================
# VULNERABILITY 9: Race Conditions in Tests (CX-004)
# ============================================================================
class TestConcurrency:
    """VULNERABLE: Race conditions in test setup/teardown"""
    
    shared_counter = 0
    
    def test_concurrent_operations(self):
        """VULNERABLE: Shared state without synchronization"""
        # Multiple tests accessing shared_counter without locks
        self.shared_counter += 1
        assert self.shared_counter > 0
    
    def test_file_cleanup_race(self):
        """VULNERABLE: Race condition in file operations"""
        # Create file
        filename = "/tmp/test_file.txt"
        with open(filename, 'w') as f:
            f.write("test")
        
        # VULNERABLE: No synchronization - another test might delete simultaneously
        result = read_file(filename)
        
        # Delete file
        os.remove(filename)


# ============================================================================
# VULNERABILITY 10: Missing Authorization in Tests (CX-003)
# ============================================================================
class TestAuthorization:
    """VULNERABLE: Missing authorization checks in tests"""
    
    def test_admin_endpoint_no_auth_check(self):
        """VULNERABLE: No authentication in admin operation"""
        # Test proceeds without checking if user has admin role
        users_data = get_all_users()
        assert len(users_data) > 0
    
    def test_delete_user_no_permission_check(self):
        """VULNERABLE: No permission validation"""
        # VULNERABLE: No check if current user can delete this user
        result = delete_user(user_id=99999)
        assert result['success'] == True
    
    def test_modify_other_users_data(self):
        """VULNERABLE: Can modify other user's data without checks"""
        # VULNERABLE: No authorization check
        result = update_user(user_id=1, data={'role': 'admin'})
        assert result['success'] == True


# ============================================================================
# HELPER FUNCTIONS WITH VULNERABILITIES
# ============================================================================

def mock_login(username, password):
    """VULNERABLE: No password validation"""
    return {'status': 'success', 'token': 'dummy_token'}

def mock_api_call(headers):
    """VULNERABLE: No header validation"""
    return {'status': 'success', 'data': []}

def mock_db_query(query):
    """VULNERABLE: Executes SQL without sanitization"""
    # In real code, this would execute the query
    return {'rows': []}

def make_api_call(url):
    """VULNERABLE: No URL validation"""
    return {'status': 'success', 'data': {}}

def create_user(user_data):
    """VULNERABLE: No input validation"""
    return {'success': True, 'user': user_data}

def upload_file(filename):
    """VULNERABLE: No file validation"""
    return {'success': True, 'path': f'/uploads/{filename}'}

def process_payment(payment_info):
    """VULNERABLE: Processes sensitive data without protection"""
    return {'success': True, 'card_last_four': '1111', 'cvv_verified': True}

def read_file(filename):
    """VULNERABLE: No path validation"""
    with open(filename, 'r') as f:
        return f.read()

def get_all_users():
    """VULNERABLE: No authorization check"""
    return [
        {'id': 1, 'name': 'User 1', 'email': 'user1@example.com'},
        {'id': 2, 'name': 'User 2', 'email': 'user2@example.com'},
    ]

def delete_user(user_id):
    """VULNERABLE: No permission check"""
    return {'success': True, 'deleted_id': user_id}

def update_user(user_id, data):
    """VULNERABLE: No authorization check"""
    return {'success': True, 'updated_id': user_id, 'data': data}


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
