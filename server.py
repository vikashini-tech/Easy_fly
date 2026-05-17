"""
Easy Fly Airport Management System - Complete Backend Server
Flask application with MySQL database integration for all features
"""

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
import jwt
import datetime
import uuid
import os
from functools import wraps
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
CORS(app)

# Database configuration
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'database': os.environ.get('DB_NAME', 'easy_fly_db'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci'
}

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database connection and query management"""
    
    def __init__(self, config):
        self.config = config
        
    def get_connection(self):
        """Get database connection"""
        try:
            connection = mysql.connector.connect(**self.config)
            return connection
        except Error as e:
            logger.error(f"Database connection error: {e}")
            return None
    
    def execute_query(self, query, params=None, fetch=False, fetch_one=False):
        """Execute database query"""
        connection = self.get_connection()
        if not connection:
            return None
            
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch_one:
                result = cursor.fetchone()
            elif fetch:
                result = cursor.fetchall()
            else:
                connection.commit()
                result = cursor.rowcount
                
            return result
        except Error as e:
            logger.error(f"Database query error: {e}")
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

db_manager = DatabaseManager(DB_CONFIG)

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

def get_user_from_token():
    """Helper function to get user ID from token if present"""
    token = request.headers.get('Authorization')
    if token and token.startswith('Bearer '):
        try:
            token = token.split(' ')[1]
            data = jwt.decode(token, app.secret_key, algorithms=['HS256'])
            return data['user_id']
        except:
            pass
    return None

# =============================================================================
# HEALTH CHECK AND BASIC ENDPOINTS
# =============================================================================

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'message': 'Easy Fly Backend API',
        'status': 'running',
        'version': '1.0.0',
        'endpoints': {
            'auth': ['/api/auth/login', '/api/auth/register'],
            'flights': ['/api/flights/status', '/api/flights/search', '/api/flights/arrivals', '/api/flights/departures'],
            'emergency': ['/api/emergency/contacts', '/api/emergency/report'],
            'chat': ['/api/chat/start', '/api/chat/message'],
            'map': ['/api/map/terminals', '/api/map/locations', '/api/map/search']
        }
    })

@app.route('/api/health/database', methods=['GET'])
def check_database_health():
    """Check database connectivity"""
    try:
        result = db_manager.execute_query("SELECT 1 as test", fetch_one=True)
        if result:
            return jsonify({'database': 'connected', 'status': 'healthy'}), 200
        else:
            return jsonify({'database': 'disconnected', 'status': 'unhealthy'}), 500
    except Exception as e:
        logger.error(f"Database health check error: {e}")
        return jsonify({'database': 'error', 'status': 'unhealthy', 'error': str(e)}), 500

# =============================================================================
# AUTHENTICATION ENDPOINTS
# =============================================================================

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
        
        # Check if user already exists
        existing_user = db_manager.execute_query(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username, email),
            fetch_one=True
        )
        
        if existing_user:
            return jsonify({'error': 'User already exists'}), 409
        
        # Hash password and create user
        password_hash = generate_password_hash(password)
        
        query = """
        INSERT INTO users (username, email, password_hash, full_name, phone)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        result = db_manager.execute_query(
            query, 
            (username, email, password_hash, full_name, phone)
        )
        
        if result:
            return jsonify({'message': 'User registered successfully'}), 201
        else:
            return jsonify({'error': 'Registration failed'}), 500
            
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
        
        # Find user by username or email
        user = db_manager.execute_query("""
            SELECT id, username, email, password_hash, full_name, is_active 
            FROM users 
            WHERE (username = %s OR email = %s) AND is_active = TRUE
        """, (username_or_email, username_or_email), fetch_one=True)
        
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Update last login
        db_manager.execute_query(
            "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s",
            (user['id'],)
        )
        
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

@app.route('/api/auth/logout', methods=['POST'])
@token_required
def logout(current_user_id):
    """User logout"""
    # In a production environment, you might want to blacklist the token
    return jsonify({'message': 'Logged out successfully'}), 200

# =============================================================================
# FLIGHT STATUS ENDPOINTS
# =============================================================================

@app.route('/api/flights/status', methods=['GET'])
def get_flight_status():
    """Get flight status by flight number and date"""
    try:
        flight_number = request.args.get('flight_number')
        departure_date = request.args.get('departure_date')
        
        if not flight_number:
            return jsonify({'error': 'Flight number is required'}), 400
        
        query = """
        SELECT f.*, 
               ai.airline_name, ai.airline_code,
               dep.airport_name as departure_airport, dep.airport_code as departure_code,
               arr.airport_name as arrival_airport, arr.airport_code as arrival_code
        FROM flights f
        JOIN airlines ai ON f.airline_id = ai.id
        JOIN airports dep ON f.departure_airport_id = dep.id
        JOIN airports arr ON f.arrival_airport_id = arr.id
        WHERE f.flight_number = %s
        """
        params = [flight_number]
        
        if departure_date:
            query += " AND DATE(f.scheduled_departure) = %s"
            params.append(departure_date)
            
        query += " ORDER BY f.scheduled_departure DESC LIMIT 1"
        
        flight = db_manager.execute_query(query, params, fetch_one=True)
        
        if not flight:
            return jsonify({'error': 'Flight not found'}), 404
        
        # Format response
        response = {
            'flight_number': flight['flight_number'],
            'airline': {
                'code': flight['airline_code'],
                'name': flight['airline_name']
            },
            'route': f"{flight['departure_airport']} ({flight['departure_code']}) to {flight['arrival_airport']} ({flight['arrival_code']})",
            'departure': {
                'scheduled': flight['scheduled_departure'].isoformat(),
                'estimated': flight['estimated_departure'].isoformat() if flight['estimated_departure'] else flight['scheduled_departure'].isoformat(),
                'actual': flight['actual_departure'].isoformat() if flight['actual_departure'] else None,
                'terminal': flight['departure_terminal'],
                'gate': flight['departure_gate']
            },
            'arrival': {
                'scheduled': flight['scheduled_arrival'].isoformat(),
                'estimated': flight['estimated_arrival'].isoformat() if flight['estimated_arrival'] else flight['scheduled_arrival'].isoformat(),
                'actual': flight['actual_arrival'].isoformat() if flight['actual_arrival'] else None,
                'terminal': flight['arrival_terminal'],
                'baggage_claim': flight['baggage_claim']
            },
            'status': flight['status']
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Flight status error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/arrivals', methods=['GET'])
def get_arrivals():
    """Get arrival flights for a specific date"""
    try:
        date = request.args.get('date', datetime.date.today().isoformat())
        
        query = """
        SELECT f.*, 
               ai.airline_name, ai.airline_code,
               dep.airport_name as departure_airport, dep.airport_code as departure_code,
               arr.airport_name as arrival_airport, arr.airport_code as arrival_code
        FROM flights f
        JOIN airlines ai ON f.airline_id = ai.id
        JOIN airports dep ON f.departure_airport_id = dep.id
        JOIN airports arr ON f.arrival_airport_id = arr.id
        WHERE DATE(f.scheduled_arrival) = %s
        ORDER BY f.scheduled_arrival
        """
        
        flights = db_manager.execute_query(query, (date,), fetch=True)
        
        result = []
        for flight in flights or []:\n            result.append({\n                'flight_number': flight['flight_number'],\n                'airline': flight['airline_name'],\n                'from': f\"{flight['departure_airport']} ({flight['departure_code']})\",\n                'scheduled_arrival': flight['scheduled_arrival'].strftime('%H:%M'),\n                'estimated_arrival': flight['estimated_arrival'].strftime('%H:%M') if flight['estimated_arrival'] else flight['scheduled_arrival'].strftime('%H:%M'),\n                'terminal': flight['arrival_terminal'],\n                'baggage_claim': flight['baggage_claim'],\n                'status': flight['status']\n            })\n        \n        return jsonify({'arrivals': result}), 200\n        \n    except Exception as e:\n        logger.error(f\"Arrivals error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/flights/departures', methods=['GET'])\ndef get_departures():\n    \"\"\"Get departure flights for a specific date\"\"\"\n    try:\n        date = request.args.get('date', datetime.date.today().isoformat())\n        \n        query = \"\"\"\n        SELECT f.*, \n               ai.airline_name, ai.airline_code,\n               dep.airport_name as departure_airport, dep.airport_code as departure_code,\n               arr.airport_name as arrival_airport, arr.airport_code as arrival_code\n        FROM flights f\n        JOIN airlines ai ON f.airline_id = ai.id\n        JOIN airports dep ON f.departure_airport_id = dep.id\n        JOIN airports arr ON f.arrival_airport_id = arr.id\n        WHERE DATE(f.scheduled_departure) = %s\n        ORDER BY f.scheduled_departure\n        \"\"\"\n        \n        flights = db_manager.execute_query(query, (date,), fetch=True)\n        \n        result = []\n        for flight in flights or []:\n            result.append({\n                'flight_number': flight['flight_number'],\n                'airline': flight['airline_name'],\n                'to': f\"{flight['arrival_airport']} ({flight['arrival_code']})\",\n                'scheduled_departure': flight['scheduled_departure'].strftime('%H:%M'),\n                'estimated_departure': flight['estimated_departure'].strftime('%H:%M') if flight['estimated_departure'] else flight['scheduled_departure'].strftime('%H:%M'),\n                'terminal': flight['departure_terminal'],\n                'gate': flight['departure_gate'],\n                'status': flight['status']\n            })\n        \n        return jsonify({'departures': result}), 200\n        \n    except Exception as e:\n        logger.error(f\"Departures error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n# =============================================================================\n# EMERGENCY SYSTEM ENDPOINTS\n# =============================================================================\n\n@app.route('/api/emergency/contacts', methods=['GET'])\ndef get_emergency_contacts():\n    \"\"\"Get all active emergency contacts\"\"\"\n    try:\n        contacts = db_manager.execute_query(\"\"\"\n            SELECT contact_type, phone_number, department, location\n            FROM emergency_contacts \n            WHERE is_active = TRUE\n            ORDER BY contact_type\n        \"\"\", fetch=True)\n        \n        return jsonify({'contacts': contacts or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Emergency contacts error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/emergency/report', methods=['POST'])\ndef report_emergency():\n    \"\"\"Report an emergency incident\"\"\"\n    try:\n        data = request.get_json()\n        incident_type = data.get('incident_type')\n        description = data.get('description')\n        location = data.get('location')\n        contact_phone = data.get('contact_phone')\n        priority = data.get('priority', 'Medium')\n        \n        user_id = get_user_from_token()\n        \n        if not incident_type:\n            return jsonify({'error': 'Incident type is required'}), 400\n        \n        query = \"\"\"\n        INSERT INTO emergency_incidents (user_id, incident_type, description, location, \n                                       contact_phone, priority)\n        VALUES (%s, %s, %s, %s, %s, %s)\n        \"\"\"\n        \n        result = db_manager.execute_query(\n            query,\n            (user_id, incident_type, description, location, contact_phone, priority)\n        )\n        \n        if result:\n            return jsonify({'message': 'Emergency reported successfully'}), 201\n        else:\n            return jsonify({'error': 'Failed to report emergency'}), 500\n            \n    except Exception as e:\n        logger.error(f\"Emergency report error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/emergency/incidents', methods=['GET'])\n@token_required\ndef get_user_incidents(current_user_id):\n    \"\"\"Get user's emergency incidents\"\"\"\n    try:\n        incidents = db_manager.execute_query(\"\"\"\n            SELECT id, incident_type, description, location, status, priority, created_at\n            FROM emergency_incidents \n            WHERE user_id = %s\n            ORDER BY created_at DESC\n        \"\"\", (current_user_id,), fetch=True)\n        \n        return jsonify({'incidents': incidents or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Get incidents error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n# =============================================================================\n# AI CHATBOT ENDPOINTS\n# =============================================================================\n\n@app.route('/api/chat/start', methods=['POST'])\ndef start_chat_session():\n    \"\"\"Start a new chat session\"\"\"\n    try:\n        session_id = str(uuid.uuid4())\n        user_id = get_user_from_token()\n        \n        query = \"\"\"\n        INSERT INTO chat_sessions (user_id, session_id)\n        VALUES (%s, %s)\n        \"\"\"\n        \n        result = db_manager.execute_query(query, (user_id, session_id))\n        \n        if result:\n            return jsonify({\n                'session_id': session_id,\n                'message': 'Chat session started'\n            }), 201\n        else:\n            return jsonify({'error': 'Failed to start chat session'}), 500\n            \n    except Exception as e:\n        logger.error(f\"Start chat error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/chat/message', methods=['POST'])\ndef send_chat_message():\n    \"\"\"Send a message and get AI response\"\"\"\n    try:\n        data = request.get_json()\n        session_id = data.get('session_id')\n        message_text = data.get('message_text')\n        \n        if not session_id or not message_text:\n            return jsonify({'error': 'Session ID and message text are required'}), 400\n        \n        # Store user message\n        db_manager.execute_query(\"\"\"\n            INSERT INTO chat_messages (session_id, message_type, message_text)\n            VALUES (%s, 'user', %s)\n        \"\"\", (session_id, message_text))\n        \n        # Generate AI response\n        ai_response = generate_ai_response(message_text, session_id)\n        \n        # Store AI response\n        db_manager.execute_query(\"\"\"\n            INSERT INTO chat_messages (session_id, message_type, message_text)\n            VALUES (%s, 'assistant', %s)\n        \"\"\", (session_id, ai_response))\n        \n        return jsonify({\n            'response': ai_response,\n            'session_id': session_id\n        }), 200\n        \n    except Exception as e:\n        logger.error(f\"Chat message error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\ndef generate_ai_response(message_text, session_id):\n    \"\"\"Generate AI response based on message text with database lookups\"\"\"\n    message_lower = message_text.lower()\n    \n    # Flight-related queries with database lookup\n    if 'flight' in message_lower and any(keyword in message_lower for keyword in ['status', 'time', 'delay']):\n        # Try to extract flight number from message\n        import re\n        flight_match = re.search(r'([A-Z]{1,3}\\d{3,4})', message_text.upper())\n        if flight_match:\n            flight_number = flight_match.group(1)\n            flight = db_manager.execute_query(\"\"\"\n                SELECT f.flight_number, f.status, f.departure_gate, f.departure_terminal\n                FROM flights f \n                WHERE f.flight_number = %s \n                ORDER BY f.scheduled_departure DESC LIMIT 1\n            \"\"\", (flight_number,), fetch_one=True)\n            \n            if flight:\n                return f\"Flight {flight['flight_number']} is currently {flight['status']}. It departs from Terminal {flight['departure_terminal']}, Gate {flight['departure_gate']}.\"\n        \n        return \"I can help you check flight status! Please provide your flight number and departure date, or visit the Flight Status page for detailed information.\"\n    \n    # Gate-related queries with database lookup\n    elif 'gate' in message_lower:\n        gate_match = re.search(r'gate\\s*([a-z]?\\d+)', message_lower)\n        if gate_match:\n            gate_number = gate_match.group(1).upper()\n            location = db_manager.execute_query(\"\"\"\n                SELECT ml.*, mt.terminal_name \n                FROM map_locations ml\n                JOIN map_terminals mt ON ml.terminal_id = mt.id\n                WHERE ml.location_name LIKE %s AND ml.location_type = 'Gate'\n            \"\"\", (f\"%{gate_number}%\",), fetch_one=True)\n            \n            if location:\n                floor_info = f\"Floor {location['floor_level']}\" if location['floor_level'] > 0 else \"Ground Floor\"\n                return f\"Gate {gate_number} is located in {location['terminal_name']}, {floor_info}. {location['description']}\"\n        \n        return \"Please specify the gate number you're looking for. I can provide directions to specific gates.\"\n    \n    # Location search\n    elif any(keyword in message_lower for keyword in ['where is', 'location of', 'find']):\n        # Extract location name\n        location_terms = ['restroom', 'restaurant', 'shop', 'security', 'check-in', 'baggage', 'lounge']\n        for term in location_terms:\n            if term in message_lower:\n                locations = db_manager.execute_query(\"\"\"\n                    SELECT ml.location_name, ml.description, mt.terminal_name, ml.floor_level\n                    FROM map_locations ml\n                    JOIN map_terminals mt ON ml.terminal_id = mt.id\n                    WHERE ml.location_type LIKE %s AND ml.is_active = TRUE\n                    LIMIT 3\n                \"\"\", (f\"%{term}%\",), fetch=True)\n                \n                if locations:\n                    response = f\"Here are {term} locations:\\n\"\n                    for loc in locations:\n                        floor_info = f\"Floor {loc['floor_level']}\" if loc['floor_level'] > 0 else \"Ground Floor\"\n                        response += f\"• {loc['location_name']} - {loc['terminal_name']}, {floor_info}\\n\"\n                    return response\n        \n        return \"Could you be more specific about what location you're looking for? I can help find gates, restaurants, shops, security checkpoints, and more.\"\n    \n    # Baggage-related queries\n    elif 'baggage' in message_lower or 'luggage' in message_lower:\n        if 'lost' in message_lower:\n            return \"If you have lost luggage, please contact the Lost & Found department at 044-2256-0554 or visit their counter in the arrivals hall.\"\n        elif 'allowance' in message_lower:\n            return \"Baggage allowance varies by airline and ticket class. Please check with your specific airline or refer to your ticket details. Generally, liquids in carry-on must be 100ml or less.\"\n        else:\n            return \"For baggage-related queries, you can contact Lost & Found at 044-2256-0554. Baggage claim locations are shown on flight status information.\"\n    \n    # Emergency queries\n    elif 'emergency' in message_lower or 'help' in message_lower:\n        contacts = db_manager.execute_query(\"\"\"\n            SELECT contact_type, phone_number, department\n            FROM emergency_contacts \n            WHERE is_active = TRUE\n        \"\"\", fetch=True)\n        \n        if contacts:\n            response = \"Emergency contacts:\\n\"\n            for contact in contacts:\n                response += f\"• {contact['department']}: {contact['phone_number']}\\n\"\n            return response\n        else:\n            return \"For emergencies, call airport security at 044-2256-0551, medical services at 044-2256-0552, or use the SOS button on the Emergency page.\"\n    \n    # Greetings\n    elif any(greeting in message_lower for greeting in ['hello', 'hi', 'hey']):\n        return \"Hello! I'm your Easy Fly AI Assistant. I can help you with airport navigation, flight information, emergency contacts, and general airport procedures. How can I assist you today?\"\n    \n    # Thank you\n    elif 'thank' in message_lower:\n        return \"You're welcome! Is there anything else I can help you with regarding your airport experience?\"\n    \n    # Default response\n    else:\n        return \"I'm here to help with airport navigation, flight information, and general airport procedures. You can ask me about gate locations, flight status, security procedures, or emergency contacts. How can I assist you?\"\n\n@app.route('/api/chat/history', methods=['GET'])\ndef get_chat_history():\n    \"\"\"Get chat history for a session\"\"\"\n    try:\n        session_id = request.args.get('session_id')\n        \n        if not session_id:\n            return jsonify({'error': 'Session ID is required'}), 400\n        \n        messages = db_manager.execute_query(\"\"\"\n            SELECT message_type, message_text, timestamp\n            FROM chat_messages \n            WHERE session_id = %s\n            ORDER BY timestamp ASC\n        \"\"\", (session_id,), fetch=True)\n        \n        return jsonify({'messages': messages or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Chat history error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n# =============================================================================\n# MAP API ENDPOINTS\n# =============================================================================\n\n@app.route('/api/map/terminals', methods=['GET'])\ndef get_terminals():\n    \"\"\"Get all active terminals\"\"\"\n    try:\n        terminals = db_manager.execute_query(\"\"\"\n            SELECT id, terminal_name, terminal_code\n            FROM map_terminals \n            WHERE is_active = TRUE\n            ORDER BY terminal_name\n        \"\"\", fetch=True)\n        \n        return jsonify({'terminals': terminals or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Get terminals error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/map/locations', methods=['GET'])\ndef get_map_locations():\n    \"\"\"Get map locations by terminal and/or type\"\"\"\n    try:\n        terminal_id = request.args.get('terminal_id')\n        location_type = request.args.get('location_type')\n        floor_level = request.args.get('floor_level')\n        \n        query = \"\"\"\n        SELECT ml.*, mt.terminal_name, mt.terminal_code\n        FROM map_locations ml\n        JOIN map_terminals mt ON ml.terminal_id = mt.id\n        WHERE ml.is_active = TRUE\n        \"\"\"\n        params = []\n        \n        if terminal_id:\n            query += \" AND ml.terminal_id = %s\"\n            params.append(terminal_id)\n        \n        if location_type:\n            query += \" AND ml.location_type = %s\"\n            params.append(location_type)\n            \n        if floor_level is not None:\n            query += \" AND ml.floor_level = %s\"\n            params.append(floor_level)\n        \n        query += \" ORDER BY ml.terminal_id, ml.floor_level, ml.location_name\"\n        \n        locations = db_manager.execute_query(query, params, fetch=True)\n        \n        return jsonify({'locations': locations or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Get map locations error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/map/search', methods=['GET'])\ndef search_map_locations():\n    \"\"\"Search map locations by name or type\"\"\"\n    try:\n        search_term = request.args.get('q', '').strip()\n        \n        if not search_term:\n            return jsonify({'error': 'Search term is required'}), 400\n        \n        query = \"\"\"\n        SELECT ml.*, mt.terminal_name, mt.terminal_code\n        FROM map_locations ml\n        JOIN map_terminals mt ON ml.terminal_id = mt.id\n        WHERE ml.is_active = TRUE \n        AND (ml.location_name LIKE %s OR ml.description LIKE %s OR ml.location_type LIKE %s)\n        ORDER BY ml.location_name\n        LIMIT 10\n        \"\"\"\n        \n        search_pattern = f\"%{search_term}%\"\n        locations = db_manager.execute_query(\n            query, \n            (search_pattern, search_pattern, search_pattern), \n            fetch=True\n        )\n        \n        return jsonify({'locations': locations or []}), 200\n        \n    except Exception as e:\n        logger.error(f\"Search map locations error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n@app.route('/api/map/directions', methods=['POST'])\ndef get_directions():\n    \"\"\"Get directions between two locations\"\"\"\n    try:\n        data = request.get_json()\n        from_location = data.get('from')\n        to_location = data.get('to')\n        \n        if not from_location or not to_location:\n            return jsonify({'error': 'From and to locations are required'}), 400\n        \n        # Find both locations\n        from_loc = db_manager.execute_query(\"\"\"\n            SELECT ml.*, mt.terminal_name \n            FROM map_locations ml\n            JOIN map_terminals mt ON ml.terminal_id = mt.id\n            WHERE ml.location_name LIKE %s AND ml.is_active = TRUE\n            LIMIT 1\n        \"\"\", (f\"%{from_location}%\",), fetch_one=True)\n        \n        to_loc = db_manager.execute_query(\"\"\"\n            SELECT ml.*, mt.terminal_name \n            FROM map_locations ml\n            JOIN map_terminals mt ON ml.terminal_id = mt.id\n            WHERE ml.location_name LIKE %s AND ml.is_active = TRUE\n            LIMIT 1\n        \"\"\", (f\"%{to_location}%\",), fetch_one=True)\n        \n        if not from_loc or not to_loc:\n            return jsonify({'error': 'One or both locations not found'}), 404\n        \n        # Generate directions\n        directions = generate_directions(from_loc, to_loc)\n        \n        return jsonify({\n            'from': {\n                'name': from_loc['location_name'],\n                'terminal': from_loc['terminal_name'],\n                'floor': from_loc['floor_level']\n            },\n            'to': {\n                'name': to_loc['location_name'],\n                'terminal': to_loc['terminal_name'],\n                'floor': to_loc['floor_level']\n            },\n            'directions': directions\n        }), 200\n        \n    except Exception as e:\n        logger.error(f\"Directions error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\ndef generate_directions(from_loc, to_loc):\n    \"\"\"Generate simple text directions between locations\"\"\"\n    directions = []\n    \n    # Check if same terminal\n    if from_loc['terminal_id'] == to_loc['terminal_id']:\n        if from_loc['floor_level'] != to_loc['floor_level']:\n            if to_loc['floor_level'] > from_loc['floor_level']:\n                directions.append(f\"Take the elevator or stairs up to Floor {to_loc['floor_level']}\")\n            else:\n                directions.append(f\"Take the elevator or stairs down to Floor {to_loc['floor_level']}\")\n        \n        directions.append(f\"Navigate to {to_loc['location_name']} in {to_loc['terminal_name']}\")\n    else:\n        directions.append(f\"Exit {from_loc['terminal_name']}\")\n        directions.append(f\"Follow signs to {to_loc['terminal_name']}\")\n        if to_loc['floor_level'] != 0:\n            directions.append(f\"Take elevator to Floor {to_loc['floor_level']}\")\n        directions.append(f\"Navigate to {to_loc['location_name']}\")\n    \n    if to_loc['contact_info']:\n        directions.append(f\"Contact: {to_loc['contact_info']}\")\n    \n    return directions\n\n# =============================================================================\n# USER PROFILE ENDPOINTS\n# =============================================================================\n\n@app.route('/api/user/profile', methods=['GET'])\n@token_required\ndef get_user_profile(current_user_id):\n    \"\"\"Get user profile\"\"\"\n    try:\n        user = db_manager.execute_query(\"\"\"\n            SELECT id, username, email, full_name, phone, created_at, last_login\n            FROM users \n            WHERE id = %s AND is_active = TRUE\n        \"\"\", (current_user_id,), fetch_one=True)\n        \n        if not user:\n            return jsonify({'error': 'User not found'}), 404\n        \n        return jsonify({'user': user}), 200\n        \n    except Exception as e:\n        logger.error(f\"Get profile error: {e}\")\n        return jsonify({'error': 'Internal server error'}), 500\n\n# =============================================================================\n# INITIALIZATION AND STARTUP\n# =============================================================================\n\ndef initialize_app():\n    \"\"\"Initialize application and database\"\"\"\n    logger.info(\"Starting Easy Fly Backend Server...\")\n    \n    # Test database connection\n    try:\n        result = db_manager.execute_query(\"SELECT 1\", fetch_one=True)\n        if result:\n            logger.info(\"Database connection successful\")\n        else:\n            logger.error(\"Database connection failed\")\n            return False\n    except Exception as e:\n        logger.error(f\"Database initialization error: {e}\")\n        logger.info(\"Please ensure MySQL is running and database credentials are correct\")\n        return False\n    \n    logger.info(\"Easy Fly Backend Server initialized successfully\")\n    return True\n\nif __name__ == '__main__':\n    import re\n    \n    if initialize_app():\n        print(\"\\n\" + \"=\"*50)\n        print(\"🛫 EASY FLY BACKEND SERVER\")\n        print(\"=\"*50)\n        print(f\"Server running at: http://127.0.0.1:5000\")\n        print(\"\\nAvailable API endpoints:\")\n        print(\"📝 Authentication:\")\n        print(\"  POST /api/auth/register\")\n        print(\"  POST /api/auth/login\")\n        print(\"  POST /api/auth/logout\")\n        print(\"\\n✈️  Flight Status:\")\n        print(\"  GET  /api/flights/status?flight_number=AI123&departure_date=2025-09-04\")\n        print(\"  GET  /api/flights/arrivals?date=2025-09-04\")\n        print(\"  GET  /api/flights/departures?date=2025-09-04\")\n        print(\"\\n🚨 Emergency:\")\n        print(\"  GET  /api/emergency/contacts\")\n        print(\"  POST /api/emergency/report\")\n        print(\"\\n🤖 AI Chatbot:\")\n        print(\"  POST /api/chat/start\")\n        print(\"  POST /api/chat/message\")\n        print(\"  GET  /api/chat/history?session_id=<id>\")\n        print(\"\\n🗺️  Map & Locations:\")\n        print(\"  GET  /api/map/terminals\")\n        print(\"  GET  /api/map/locations\")\n        print(\"  GET  /api/map/search?q=<search_term>\")\n        print(\"  POST /api/map/directions\")\n        print(\"\\n👤 User Profile:\")\n        print(\"  GET  /api/user/profile\")\n        print(\"\\n🔍 Health Check:\")\n        print(\"  GET  /\")\n        print(\"  GET  /api/health/database\")\n        print(\"=\"*50)\n        \n        app.run(\n            debug=os.environ.get('FLASK_DEBUG', 'True').lower() == 'true',\n            host=os.environ.get('API_HOST', '127.0.0.1'),\n            port=int(os.environ.get('API_PORT', 5000))\n        )\n    else:\n        print(\"\\n❌ Failed to initialize server. Please check your database configuration.\")\n        print(\"\\nSteps to set up:\")\n        print(\"1. Install MySQL and start the service\")\n        print(\"2. Create a .env file from .env.example\")\n        print(\"3. Update database credentials in .env\")\n        print(\"4. Run: python database.py (to test connection)\")\n        print(\"5. Run: python server.py (to start the server)\")
