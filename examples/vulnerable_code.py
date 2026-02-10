"""
Example vulnerable code for testing the security auditor
"""
import os
import sqlite3
from flask import Flask, request

app = Flask(__name__)

# VULNERABILITY: Hardcoded credentials
API_KEY = "sk-1234567890abcdef"
DATABASE_PASSWORD = "admin123"

@app.route('/user')
def get_user():
    # VULNERABILITY: SQL Injection
    user_id = request.args.get('id')
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE id = " + user_id
    cursor.execute(query)
    return cursor.fetchone()

@app.route('/search')
def search():
    # VULNERABILITY: Command Injection
    search_term = request.args.get('term')
    result = os.system(f"grep {search_term} /var/log/app.log")
    return str(result)

@app.route('/file')
def read_file():
    # VULNERABILITY: Path Traversal
    filename = request.args.get('name')
    with open('/uploads/' + filename, 'r') as f:
        return f.read()

@app.route('/render')
def render_html():
    # VULNERABILITY: XSS (if used in template)
    user_input = request.args.get('content')
    # This would be dangerous if rendered directly
    return f"<div>{user_input}</div>"

# VULNERABILITY: Weak Cryptography
import hashlib
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

if __name__ == '__main__':
    app.run(debug=True)
