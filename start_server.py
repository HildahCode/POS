import sys
print("Python version:", sys.version)
print("Starting Irene Shopping Server...")

try:
    from flask import Flask
    print("Flask imported successfully")
    
    app = Flask(__name__)
    
    @app.route('/')
    def hello():
        return "Hello! Irene Shopping Server is working!"
    
    if __name__ == '__main__':
        print("Server will start on http://localhost:5000")
        app.run(debug=True, port=5000)
        
except ImportError as e:
    print("Import error:", e)
except Exception as e:
    print("Other error:", e)