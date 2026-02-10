"""
Example of secure code - fixes for common vulnerabilities
"""
import os
import sqlite3
from flask import Flask, request, escape
import hashlib
import secrets
from pathlib import Path

app = Flask(__name__)

# SECURE: Use environment variables for secrets
API_KEY = os.environ.get('API_KEY')
DATABASE_PASSWORD = os.environ.get('DB_PASSWORD')

@app.route('/user')
def get_user():
    # SECURE: Parameterized query prevents SQL injection
    user_id = request.args.get('id')
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cursor.fetchone()

@app.route('/search')
def search():
    # SECURE: Use subprocess with argument list, not shell
    import subprocess
    search_term = request.args.get('term')
    # Validate input
    if not search_term.isalnum():
        return "Invalid search term", 400
    result = subprocess.run(
        ['grep', search_term, '/var/log/app.log'],
        capture_output=True,
        text=True
    )
    return result.stdout

@app.route('/file')
def read_file():
    # SECURE: Validate and sanitize file path
    filename = request.args.get('name')
    # Only allow alphanumeric and specific characters
    if not filename.replace('_', '').replace('-', '').isalnum():
        return "Invalid filename", 400
    
    # Use Path to prevent traversal
    base_dir = Path('/uploads')
    file_path = (base_dir / filename).resolve()
    
    # Ensure file is within allowed directory
    if not str(file_path).startswith(str(base_dir)):
        return "Access denied", 403
    
    with open(file_path, 'r') as f:
        return f.read()

@app.route('/render')
def render_html():
    # SECURE: Escape user input
    user_input = request.args.get('content')
    safe_content = escape(user_input)
    return f"<div>{safe_content}</div>"

# SECURE: Use strong hashing with salt
def hash_password(password):
    salt = secrets.token_bytes(32)
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)

if __name__ == '__main__':
    app.run(debug=False)  # Never run debug in production
