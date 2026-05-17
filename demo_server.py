"""
Easy Fly Airport Management System - Demo Server
SQLite version for easy demonstration without MySQL setup
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import jwt
import datetime
import uuid
import os
from functools import wraps
import logging
import json

app = Flask(__name__)
app.secret_key = 'demo-secret-key-for-easy-fly-2025'
CORS(app)

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# SQLite database file
DB_FILE = 'easy_fly_demo.db'

def init_sqlite_database():
    """Initialize SQLite database with sample data"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Create flights table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                flight_number TEXT NOT NULL,
                airline_name TEXT NOT NULL,
                departure_airport TEXT NOT NULL,
                arrival_airport TEXT NOT NULL,
                scheduled_departure TEXT NOT NULL,
                scheduled_arrival TEXT NOT NULL,
                estimated_departure TEXT,
                estimated_arrival TEXT,
                departure_terminal TEXT,
                departure_gate TEXT,
                arrival_terminal TEXT,
                baggage_claim TEXT,
                status TEXT DEFAULT 'Scheduled'
            )
        ''')
        
        # Create emergency_contacts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emergency_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contact_type TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                department TEXT NOT NULL,
                location TEXT,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Create chat_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT UNIQUE NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Create chat_messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                message_type TEXT NOT NULL,
                message_text TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert sample data if not exists
        cursor.execute("SELECT COUNT(*) FROM flights")
        if cursor.fetchone()[0] == 0:
            sample_flights = [
                ('AI123', 'Air India', 'Coimbatore (CJB)', 'Delhi (DEL)', 
                 '2025-09-04 10:00:00', '2025-09-04 12:30:00', '2025-09-04 10:00:00', '2025-09-04 12:30:00',
                 '1', 'A12', '3', 'Carousel 5', 'On Time'),
                ('6E456', 'IndiGo', 'Coimbatore (CJB)', 'Mumbai (BOM)', 
                 '2025-09-04 13:15:00', '2025-09-04 15:00:00', '2025-09-04 13:45:00', '2025-09-04 15:30:00',
                 '1', 'B07', '2', 'Carousel 2', 'Delayed'),
                ('SG789', 'SpiceJet', 'Coimbatore (CJB)', 'Bangalore (BLR)', 
                 '2025-09-04 16:30:00', '2025-09-04 18:45:00', '2025-09-04 16:30:00', '2025-09-04 18:45:00',
                 '2', 'C03', '1', 'Carousel 1', 'On Time')
            ]
            
            cursor.executemany('''
                INSERT INTO flights (flight_number, airline_name, departure_airport, arrival_airport,
                                   scheduled_departure, scheduled_arrival, estimated_departure, estimated_arrival,
                                   departure_terminal, departure_gate, arrival_terminal, baggage_claim, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', sample_flights)
        
        # Insert emergency contacts if not exists
        cursor.execute("SELECT COUNT(*) FROM emergency_contacts")
        if cursor.fetchone()[0] == 0:
            emergency_contacts = [
                ('Security', '044-2256-0551', 'Airport Security', 'Terminal 1, 2, 3', 1),
                ('Medical', '044-2256-0552', 'Medical Services', 'Terminal 1 - Ground Floor', 1),
                ('Lost_Found', '044-2256-0554', 'Lost & Found', 'Arrivals Hall', 1),
                ('General', '044-2256-0555', 'General Information', 'Information Desk', 1)
            ]
            
            cursor.executemany('''
                INSERT INTO emergency_contacts (contact_type, phone_number, department, location, is_active)
                VALUES (?, ?, ?, ?, ?)
            ''', emergency_contacts)
        
        # Create test user if not exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'testuser'")
        if cursor.fetchone()[0] == 0:
            password_hash = generate_password_hash('password123')
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (?, ?, ?, ?, ?)
            ''', ('testuser', 'test@example.com', password_hash, 'Test User', '+91-9999999999'))
        
        conn.commit()
        logger.info("SQLite database initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        return False
    finally:
        conn.close()

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token and token.startswith('Bearer '):
            token = token.split(' ')[1]
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
            
        try:
            data = jwt.decode(token, app.secret_key, algorithms=['HS256'])
            current_user_id = data['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid'}), 401
            
        return f(current_user_id, *args, **kwargs)
    return decorated

# API Endpoints

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'message': 'Easy Fly Backend API (Demo Version)',
        'status': 'running',
        'version': '1.0.0-demo',
        'database': 'SQLite',
        'endpoints': {
            'auth': ['/api/auth/login', '/api/auth/register'],
            'flights': ['/api/flights/status', '/api/flights/arrivals', '/api/flights/departures'],
            'emergency': ['/api/emergency/contacts', '/api/emergency/report'],
            'chat': ['/api/chat/start', '/api/chat/message'],
            'health': ['/api/health/database']
        }
    })

@app.route('/api/health/database', methods=['GET'])
def check_database_health():
    """Check database connectivity"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        conn.close()
        return jsonify({'database': 'connected', 'status': 'healthy', 'type': 'SQLite'}), 200
    except Exception as e:
        return jsonify({'database': 'error', 'status': 'unhealthy', 'error': str(e)}), 500

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration"""
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        full_name = data.get('full_name')
        phone = data.get('phone')
        
        if not all([username, email, password]):
            return jsonify({'error': 'Username, email, and password are required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': 'User already exists'}), 409
        
        # Create user
        password_hash = generate_password_hash(password)
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, phone)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, password_hash, full_name, phone))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'User registered successfully'}), 201
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        username_or_email = data.get('username_or_email')
        password = data.get('password')
        
        if not username_or_email or not password:
            return jsonify({'error': 'Username/email and password are required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, password_hash, full_name, is_active 
            FROM users 
            WHERE (username = ? OR email = ?) AND is_active = 1
        ''', (username_or_email, username_or_email))
        
        user = cursor.fetchone()
        conn.close()
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': user['id'],
            'username': user['username'],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.secret_key, algorithm='HS256')
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'full_name': user['full_name']
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/status', methods=['GET'])
def get_flight_status():
    """Get flight status by flight number"""
    try:
        flight_number = request.args.get('flight_number')
        if not flight_number:
            return jsonify({'error': 'Flight number is required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM flights WHERE flight_number = ? ORDER BY scheduled_departure DESC LIMIT 1
        ''', (flight_number,))
        
        flight = cursor.fetchone()
        conn.close()
        
        if not flight:
            return jsonify({'error': 'Flight not found'}), 404
        
        response = {
            'flight_number': flight['flight_number'],
            'airline': {'name': flight['airline_name']},
            'route': f"{flight['departure_airport']} to {flight['arrival_airport']}",
            'departure': {
                'scheduled': flight['scheduled_departure'],
                'estimated': flight['estimated_departure'] or flight['scheduled_departure'],
                'terminal': flight['departure_terminal'],
                'gate': flight['departure_gate']
            },
            'arrival': {
                'scheduled': flight['scheduled_arrival'],
                'estimated': flight['estimated_arrival'] or flight['scheduled_arrival'],
                'terminal': flight['arrival_terminal'],
                'baggage_claim': flight['baggage_claim']
            },
            'status': flight['status']
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Flight status error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/departures', methods=['GET'])
def get_departures():
    """Get departure flights"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM flights ORDER BY scheduled_departure')
        flights = cursor.fetchall()
        conn.close()
        
        result = []
        for flight in flights:
            result.append({
                'flight_number': flight['flight_number'],
                'airline': flight['airline_name'],
                'to': flight['arrival_airport'],
                'scheduled_departure': flight['scheduled_departure'].split()[1][:5] if ' ' in flight['scheduled_departure'] else flight['scheduled_departure'],
                'estimated_departure': flight['estimated_departure'].split()[1][:5] if flight['estimated_departure'] and ' ' in flight['estimated_departure'] else flight['scheduled_departure'].split()[1][:5] if ' ' in flight['scheduled_departure'] else flight['scheduled_departure'],
                'terminal': flight['departure_terminal'],
                'gate': flight['departure_gate'],
                'status': flight['status']
            })
        
        return jsonify({'departures': result}), 200
        
    except Exception as e:
        logger.error(f"Departures error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/emergency/contacts', methods=['GET'])
def get_emergency_contacts():
    """Get emergency contacts"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM emergency_contacts WHERE is_active = 1')
        contacts = cursor.fetchall()
        conn.close()
        
        result = []
        for contact in contacts:
            result.append({
                'contact_type': contact['contact_type'],
                'phone_number': contact['phone_number'],
                'department': contact['department'],
                'location': contact['location']
            })
        
        return jsonify({'contacts': result}), 200
        
    except Exception as e:
        logger.error(f"Emergency contacts error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/chat/start', methods=['POST'])
def start_chat_session():
    """Start a new chat session"""
    try:
        session_id = str(uuid.uuid4())
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('INSERT INTO chat_sessions (session_id) VALUES (?)', (session_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'session_id': session_id, 'message': 'Chat session started'}), 201
        
    except Exception as e:
        logger.error(f"Start chat error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/chat/message', methods=['POST'])
def send_chat_message():
    """Send a message and get AI response"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        message_text = data.get('message_text')
        
        if not session_id or not message_text:
            return jsonify({'error': 'Session ID and message text are required'}), 400
        
        # Generate AI response
        ai_response = generate_ai_response(message_text)
        
        # Store both messages
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chat_messages (session_id, message_type, message_text)
            VALUES (?, ?, ?)
        ''', (session_id, 'user', message_text))
        
        cursor.execute('''
            INSERT INTO chat_messages (session_id, message_type, message_text)
            VALUES (?, ?, ?)
        ''', (session_id, 'assistant', ai_response))
        
        conn.commit()
        conn.close()
        
        return jsonify({'response': ai_response, 'session_id': session_id}), 200
        
    except Exception as e:
        logger.error(f"Chat message error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def generate_ai_response(message_text):
    """Generate AI response based on message text"""
    message_lower = message_text.lower()
    
    if 'flight' in message_lower and ('status' in message_lower or 'ai123' in message_lower):
        return "Flight AI123 is currently On Time. It departs from Terminal 1, Gate A12 at 10:00 AM and arrives at Terminal 3 at 12:30 PM. Baggage claim will be at Carousel 5."
    
    elif 'gate' in message_lower:
        if 'a12' in message_lower:
            return "Gate A12 is located in Terminal 1, First Floor, near the Food Court. You can find it by following the signs for 'Gates A' after security."
        elif 'b07' in message_lower:
            return "Gate B07 is in Terminal 2, Ground Floor. Follow the signs for 'Gates B' after security checkpoint."
        else:
            return "Please specify the gate number you're looking for. I can provide directions to specific gates like A12, B07, etc."
    
    elif 'emergency' in message_lower or 'help' in message_lower:
        return "For emergencies, contact: Airport Security (044-2256-0551), Medical Services (044-2256-0552), or Lost & Found (044-2256-0554). You can also use the SOS button on the Emergency page."
    
    elif any(greeting in message_lower for greeting in ['hello', 'hi', 'hey']):
        return "Hello! I'm your Easy Fly AI Assistant. I can help you with flight information, gate locations, emergency contacts, and general airport procedures. How can I assist you today?"
    
    elif 'thank' in message_lower:
        return "You're welcome! Is there anything else I can help you with regarding your airport experience?"
    
    else:
        return "I can help you with flight information, gate locations, emergency contacts, and airport navigation. What would you like to know?"

if __name__ == '__main__':
    print("🛫 Easy Fly Demo Server Starting...")
    print("=" * 50)
    
    # Initialize database
    if init_sqlite_database():
        print("✅ SQLite database initialized successfully")
        print("✅ Sample data loaded")
        print()
        print("🚀 Server starting at: http://localhost:5000")
        print()
        print("📝 Test Credentials:")
        print("   Username: testuser")
        print("   Password: password123")
        print()
        print("🧪 Test Endpoints:")
        print("   GET  / - API status")
        print("   GET  /api/health/database - Database check")
        print("   POST /api/auth/login - User login")
        print("   GET  /api/flights/status?flight_number=AI123 - Flight status")
        print("   GET  /api/emergency/contacts - Emergency contacts")
        print()
        print("=" * 50)
        
        app.run(debug=True, host='127.0.0.1', port=5000)
    else:
        print("❌ Failed to initialize database")
