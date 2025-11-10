print("Starting Irene Shopping Enterprise Server...")

from flask import Flask, request, jsonify, session, render_template
from flask_cors import CORS
import hashlib
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'irene_shopping_secret_key_123'
CORS(app)

# Database setup
def init_db():
    try:
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        
        c.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      username TEXT UNIQUE NOT NULL,
                      password TEXT NOT NULL,
                      email TEXT,
                      full_name TEXT)''')
        
        c.execute("SELECT COUNT(*) FROM users")
        if c.fetchone()[0] == 0:
            hashed_password = hashlib.sha256('password'.encode()).hexdigest()
            c.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                      ('admin', hashed_password, 'admin@ireneshopping.com', 'Administrator'))
            print("Default user created: admin/password")
        
        conn.commit()
        conn.close()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database error: {e}")

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/test')
def test_api():
    return jsonify({'success': True, 'message': 'API is working!'})

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'})
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, hashed_password))
        user = c.fetchone()
        conn.close()
        
        if user:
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
            return jsonify({'success': False, 'message': 'Invalid username or password'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        email = data.get('email', '')
        full_name = data.get('full_name', '')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'})
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'})
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        conn = sqlite3.connect('irene_shopping.db')
        c = conn.cursor()
        
        try:
            c.execute("INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
                      (username, hashed_password, email, full_name))
            conn.commit()
            user_id = c.lastrowid
            conn.close()
            
            return jsonify({
                'success': True, 
                'message': 'Registration successful',
                'user_id': user_id
            })
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({'success': False, 'message': 'Username already exists'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

if __name__ == '__main__':
    if not os.path.exists('templates'):
        os.makedirs('templates')
        print("Created templates directory")
    
    print("Server starting on http://localhost:5000")
    print("Test with: admin / password")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)