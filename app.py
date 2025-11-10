from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import hashlib
import sqlite3
import os
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = 'irene_shopping_secret_key_12345'
CORS(app)  # Enable CORS for all routes

# Database setup
def init_db():
    try:
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        
        # Create users table if it doesn't exist
        c.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT UNIQUE NOT NULL,
                      password TEXT NOT NULL,
                      email TEXT,
                      full_name TEXT)''')
        
        # Insert a sample user if none exists
        c.execute("SELECT COUNT(*) FROM users")
        if c.fetchone()[0] == 0:
            # Default password is "password" hashed
            hashed_password = hashlib.sha256('password'.encode()).hexdigest()
            c.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                      ('admin', hashed_password, 'admin@ireneshopping.com', 'Administrator'))
            print("✅ Default user created: admin/password")
        
        conn.commit()
        conn.close()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database error: {e}")

# Initialize database on startup
init_db()

@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Irene Shopping Enterprise</title>
        <meta http-equiv="refresh" content="0; url=/login">
    </head>
    <body>
        <p>Redirecting to login page...</p>
    </body>
    </html>
    """

@app.route('/login')
def login_page():
    return render_template('index.html')

@app.route('/api/test', methods=['GET'])
def test_api():
    return jsonify({'success': True, 'message': 'API is working!'})

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No JSON data received'}), 400
            
        username = data.get('username')
        password = data.get('password')
        
        print(f"🔐 Login attempt: {username}")
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        # Check credentials against database
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, hashed_password))
        user = c.fetchone()
        conn.close()
        
        if user:
            print(f"✅ Login successful for user: {username}")
            return jsonify({
                'success': True, 
                'message': 'Login successful',
                'user': {
                    'id': user[0],
                    'username': user[1],
                    'email': user[3],
                    'full_name': user[4]
                }
            })
        else:
            print(f"❌ Login failed for user: {username}")
            return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'No JSON data received'}), 400
            
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        full_name = data.get('full_name')
        
        print(f"📝 Registration attempt: {username}, {email}")
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        # Hash the password
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        # Insert new user into database
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        
        try:
            c.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                      (username, hashed_password, email, full_name))
            conn.commit()
            user_id = c.lastrowid
            conn.close()
            
            print(f"✅ Registration successful for user: {username}")
            return jsonify({
                'success': True, 
                'message': 'Registration successful',
                'user_id': user_id
            })
        except sqlite3.IntegrityError:
            conn.close()
            print(f"❌ Registration failed - username exists: {username}")
            return jsonify({'success': False, 'message': 'Username already exists'}), 409
        except Exception as e:
            conn.close()
            print(f"❌ Database error during registration: {e}")
            return jsonify({'success': False, 'message': 'Database error'}), 500
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return jsonify({'success': False, 'message': f'Server error: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    return jsonify({'success': True, 'message': 'Logged out successfully'})

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
        print("📁 Created templates directory")
    
    print("🚀 Starting Irene Shopping Enterprise Server...")
    print("🌐 Access the application at: http://localhost:5000/login")
    print("🔑 Test credentials: admin / password")
    app.run(debug=True, host='0.0.0.0', port=5000)