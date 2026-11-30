"""
INTENTIONALLY VULNERABLE CODE FOR TESTING
This file contains multiple security vulnerabilities for testing the security agent.
DO NOT USE IN PRODUCTION.

This file is designed to test various vulnerability detection capabilities including:
- Authentication & Authorization flaws
- Cryptography weaknesses
- Injection attacks
- Sensitive data exposure
- XML/XXE vulnerabilities
- Broken access control
- Security misconfiguration
"""

from flask import Flask, request, render_template_string, session, redirect, url_for
from werkzeug.utils import secure_filename
import os
import xml.etree.ElementTree as ET
import yaml
import json
import requests
from functools import wraps
import hashlib
import base64


app = Flask(__name__)


# VULNERABILITY 1: Weak Secret Key
app.secret_key = "debug-key-change-me"  # VULNERABLE: Weak and hardcoded


# VULNERABILITY 2: XXE (XML External Entity) Attack
@app.route('/upload-xml', methods=['POST'])
def upload_xml_vulnerable():
    """Vulnerable XML parsing"""
    xml_data = request.data
    # VULNERABLE: Parsing untrusted XML without disabling external entities
    root = ET.fromstring(xml_data)
    return root.tag


# VULNERABILITY 3: YAML Deserialization
@app.route('/load-config', methods=['POST'])
def load_yaml_vulnerable():
    """Unsafe YAML loading"""
    config_data = request.get_data(as_text=True)
    # VULNERABLE: yaml.load() can execute arbitrary code
    config = yaml.load(config_data, Loader=yaml.Loader)
    return str(config)


# VULNERABILITY 4: Insecure Direct Object Reference
@app.route('/api/account/<account_id>')
def get_account_vulnerable(account_id):
    """No authorization check"""
    # VULNERABLE: Returns any account data if someone guesses the ID
    return {"account_id": account_id, "balance": 10000}


# VULNERABILITY 5: Broken Function Level Access Control
@app.route('/admin/delete-user', methods=['POST'])
def admin_delete_user():
    """Missing admin role check"""
    user_id = request.args.get('user_id')
    # VULNERABLE: No check if user is actually an admin
    return f"User {user_id} deleted"


# VULNERABILITY 6: Security Misconfiguration - Debug Mode
DEBUG = True  # VULNERABLE: Debug mode enabled in production


# VULNERABILITY 7: Insecure File Upload
@app.route('/upload', methods=['POST'])
def upload_file_vulnerable():
    """Unsafe file upload"""
    if 'file' not in request.files:
        return 'No file', 400
    
    file = request.files['file']
    # VULNERABLE: No file type validation
    # VULNERABLE: Saves with original filename allowing path traversal
    filepath = os.path.join('/app/uploads/', file.filename)
    file.save(filepath)
    return 'File uploaded'


# VULNERABILITY 8: Deserialization of Untrusted Data
@app.route('/load-object', methods=['POST'])
def load_object_vulnerable():
    """Unsafe pickle deserialization"""
    import pickle
    data = request.get_data()
    # VULNERABLE: pickle.loads() can execute arbitrary code
    obj = pickle.loads(data)
    return str(obj)


# VULNERABILITY 9: Use of Insecure Cryptography
def encrypt_data_vulnerable(data, key):
    """Uses insecure ECB mode"""
    from Crypto.Cipher import AES
    # VULNERABLE: ECB mode is insecure - identical plaintexts produce identical ciphertexts
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(data)


# VULNERABILITY 10: Insufficient Logging and Monitoring
@app.route('/login', methods=['POST'])
def login_vulnerable():
    """Insufficient security logging"""
    username = request.form.get('username')
    password = request.form.get('password')
    
    if verify_credentials(username, password):
        session['user'] = username
        # VULNERABLE: No logging of login attempts, no rate limiting
        return 'Logged in'
    
    # VULNERABLE: No logging of failed attempts
    return 'Invalid credentials', 401


# VULNERABILITY 11: Unchecked Redirect
@app.route('/redirect')
def redirect_vulnerable():
    """Open redirect vulnerability"""
    target = request.args.get('target', '/')
    # VULNERABLE: No validation of redirect target
    return redirect(target)


# VULNERABILITY 12: Cookie Security Issues
@app.route('/set-cookie')
def set_cookie_vulnerable():
    """Insecure cookie settings"""
    # VULNERABLE: No HttpOnly flag, No Secure flag, No SameSite
    response = app.make_response("OK")
    response.set_cookie('session_id', 'value123')  # Should use httponly=True, secure=True
    return response


# VULNERABILITY 13: Cross-Site Request Forgery (CSRF)
@app.route('/transfer-money', methods=['POST'])
def transfer_money_vulnerable():
    """No CSRF protection"""
    amount = request.form.get('amount')
    to_account = request.form.get('to_account')
    
    # VULNERABLE: No CSRF token validation
    # An attacker can craft a form on their site and trick users into submitting it
    process_transfer(amount, to_account)
    return "Transfer complete"


# VULNERABILITY 14: Sensitive Data Exposure in Logs
@app.route('/process-payment', methods=['POST'])
def process_payment_vulnerable():
    """Logging sensitive data"""
    card_number = request.form.get('card')
    cvv = request.form.get('cvv')
    
    # VULNERABLE: Logging sensitive payment information
    print(f"Processing payment: card={card_number}, cvv={cvv}")
    app.logger.info(f"Card: {card_number}, CVV: {cvv}")
    
    return "Payment processed"


# VULNERABILITY 15: Insecure API Endpoints
@app.route('/api/internal-data', methods=['GET'])
def get_internal_data():
    """Exposing internal API without authentication"""
    # VULNERABLE: No authentication required for sensitive data
    return {
        "database_host": "db.internal.company.com",
        "api_keys": ["key1", "key2", "key3"],
        "admin_emails": ["admin@internal.com"],
    }


# VULNERABILITY 16: Missing Security Headers
@app.after_request
def add_headers(response):
    # VULNERABLE: Missing critical security headers
    # Should have: X-Content-Type-Options, X-Frame-Options, CSP, etc.
    return response


# VULNERABILITY 17: SQL Injection in ORM
from sqlalchemy import text

@app.route('/search', methods=['GET'])
def search_vulnerable():
    """SQL Injection in SQLAlchemy"""
    query_param = request.args.get('q', '')
    # VULNERABLE: Using text() with string formatting
    query = text(f"SELECT * FROM products WHERE name LIKE '%{query_param}%'")
    # Should use: text("SELECT * FROM products WHERE name LIKE :q").bindparams(q=f'%{query_param}%')
    return str(query)


# VULNERABILITY 18: Command Injection
@app.route('/compress', methods=['POST'])
def compress_file_vulnerable():
    """Command injection via file compression"""
    filename = request.form.get('filename')
    # VULNERABLE: Unsanitized filename passed to shell command
    os.system(f"tar -czf /tmp/{filename}.tar.gz /app/data/")
    return "File compressed"


# VULNERABILITY 19: Broken Authentication
def weak_auth_check(func):
    """Weak authentication decorator"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        # VULNERABLE: Weak authentication - only checks if 'user' in session
        if 'user' in session:
            return func(*args, **kwargs)
        return "Unauthorized", 401
    return wrapper


# VULNERABILITY 20: Hardcoded API Keys and Secrets
API_KEYS = {
    'stripe': 'stripe_test_key_1234567890abcdef',
    'sendgrid': 'sendgrid_test_key_abcdefghijk',
    'aws_access_key': 'aws_test_access_key_12345678',
    'aws_secret_key': 'aws_test_secret_key_abcdefghijk',
    'database_password': 'db_test_password_AdminTest123',
    'jwt_secret': 'jwt_test_secret_change_in_prod',
}


# VULNERABILITY 21: Insecure Password Storage
def hash_password_insecure(password):
    """Weak password hashing"""
    # VULNERABLE: MD5 is broken and no salt
    return hashlib.md5(password.encode()).hexdigest()


# VULNERABILITY 22: Insufficient Input Validation
@app.route('/create-item', methods=['POST'])
def create_item_vulnerable():
    """No input validation"""
    name = request.form.get('name')
    quantity = request.form.get('quantity')
    price = request.form.get('price')
    
    # VULNERABLE: No validation of input types, length, format
    # quantity could be negative, price could be text, name could contain SQL
    db.insert('items', name=name, quantity=quantity, price=price)
    return 'Item created'


# VULNERABILITY 23: Excessive Data Exposure in API
@app.route('/api/users/<user_id>')
def get_user_excessive_data(user_id):
    """API returns too much sensitive data"""
    # VULNERABLE: Returns all user fields including password hash, security questions
    user = db.query(f"SELECT * FROM users WHERE id={user_id}")
    return json.dumps(user, default=str)


# VULNERABILITY 24: Race Condition in Transaction
@app.route('/withdraw', methods=['POST'])
def withdraw_vulnerable():
    """Race condition in financial transaction"""
    amount = int(request.form.get('amount'))
    
    # VULNERABLE: Check-then-act without atomic operation
    balance = get_user_balance()
    if balance >= amount:
        # Time window where another request could also pass check
        deduct_from_balance(amount)
        return 'Withdrawal successful'
    return 'Insufficient funds'


# VULNERABILITY 25: Using Components with Known Vulnerabilities
# VULNERABLE: Hypothetically using an old version of a vulnerable library
import requests  # Should pin version and regularly update


def helper_functions():
    """Helper functions with vulnerabilities"""
    
    # VULNERABLE: Using requests without timeout (DoS vulnerability)
    response = requests.get('https://example.com/data')
    
    # VULNERABLE: Not validating SSL certificates
    response = requests.get('https://example.com', verify=False)
    
    # VULNERABLE: Using assert for validation (removed in production)
    user_id = request.args.get('id')
    assert user_id.isdigit(), "Invalid user ID"  # Should raise proper exception


def verify_credentials(username, password):
    """Dummy verification"""
    return username == "admin"


def process_transfer(amount, to_account):
    """Dummy transfer"""
    pass


def get_user_balance():
    """Dummy balance getter"""
    return 1000


def deduct_from_balance(amount):
    """Dummy balance deductor"""
    pass


class db:
    @staticmethod
    def insert(table, **kwargs):
        pass
    
    @staticmethod
    def query(sql):
        return {}
