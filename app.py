"""
Easy Fly Airport Management System - Backend API
Flask application with MySQL database integration
"""

from flask import Flask, request, jsonify, session, render_template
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
        if token:
            token = token.split(' ')[1]  # Remove 'Bearer ' prefix
        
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

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'message': 'Easy Fly Backend API',
        'status': 'running',
        'version': '1.0.0'
    })

# Authentication endpoints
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

# Emergency endpoints
@app.route('/api/emergency/contacts', methods=['GET'])
def get_emergency_contacts():
    """Get emergency contacts"""
    try:
        query = """
        SELECT id, contact_type, phone_number, department, location 
        FROM emergency_contacts 
        WHERE is_active = TRUE
        ORDER BY contact_type
        """
        
        contacts = db_manager.execute_query(query, fetch=True)
        
        if not contacts:
            return jsonify({'contacts': []}), 200
        
        return jsonify({'contacts': contacts}), 200
        
    except Exception as e:
        logger.error(f"Emergency contacts error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/emergency/report', methods=['POST'])
@token_required
def report_emergency(current_user_id):
    """Report an emergency incident"""
    try:
        data = request.get_json()
        incident_type = data.get('incident_type')
        description = data.get('description')
        location = data.get('location')
        contact_phone = data.get('contact_phone')
        priority = data.get('priority', 'Medium')
        
        if not all([incident_type, description]):
            return jsonify({'error': 'Incident type and description are required'}), 400
        
        query = """
        INSERT INTO emergency_incidents (user_id, incident_type, description, location, 
                                       contact_phone, priority)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        result = db_manager.execute_query(
            query, 
            (current_user_id, incident_type, description, location, contact_phone, priority)
        )
        
        if result:
            return jsonify({'message': 'Emergency reported successfully', 'incident_id': result}), 201
        else:
            return jsonify({'error': 'Failed to report emergency'}), 500
            
    except Exception as e:
        logger.error(f"Emergency report error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/emergency/call/<contact_type>', methods=['POST'])
def emergency_call(contact_type):
    """Initiate emergency call"""
    try:
        # Get emergency contact for this type
        contact = db_manager.execute_query(
            "SELECT phone_number, department FROM emergency_contacts WHERE contact_type = %s AND is_active = TRUE",
            (contact_type,),
            fetch_one=True
        )
        
        if not contact:
            return jsonify({'error': 'Emergency contact not found'}), 404
        
        # In a real implementation, this would initiate an actual call
        # For now, we'll return the contact information
        return jsonify({
            'message': f'Emergency call initiated to {contact["department"]}',
            'phone_number': contact['phone_number'],
            'department': contact['department']
        }), 200
        
    except Exception as e:
        logger.error(f"Emergency call error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Map endpoints
@app.route('/api/map/locations', methods=['GET'])
def get_map_locations():
    """Get map locations"""
    try:
        location_type = request.args.get('type')
        terminal_id = request.args.get('terminal')
        floor_level = request.args.get('floor')
        
        query = """
        SELECT ml.*, mt.terminal_name, mt.terminal_code
        FROM map_locations ml
        JOIN map_terminals mt ON ml.terminal_id = mt.id
        WHERE ml.is_active = TRUE
        """
        params = []
        
        if location_type:
            query += " AND ml.location_type = %s"
            params.append(location_type)
        
        if terminal_id:
            query += " AND ml.terminal_id = %s"
            params.append(terminal_id)
            
        if floor_level is not None:
            query += " AND ml.floor_level = %s"
            params.append(floor_level)
        
        query += " ORDER BY ml.location_name"
        
        locations = db_manager.execute_query(query, params, fetch=True)
        
        return jsonify({'locations': locations or []}), 200
        
    except Exception as e:
        logger.error(f"Map locations error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/map/search', methods=['GET'])
def search_map_locations():
    """Search map locations"""
    try:
        search_term = request.args.get('q', '').strip()
        
        if not search_term:
            return jsonify({'locations': []}), 200
        
        query = """
        SELECT ml.*, mt.terminal_name, mt.terminal_code
        FROM map_locations ml
        JOIN map_terminals mt ON ml.terminal_id = mt.id
        WHERE ml.is_active = TRUE 
        AND (ml.location_name LIKE %s OR ml.description LIKE %s)
        ORDER BY ml.location_name
        """
        
        search_pattern = f"%{search_term}%"
        locations = db_manager.execute_query(query, (search_pattern, search_pattern), fetch=True)
        
        return jsonify({'locations': locations or []}), 200
        
    except Exception as e:
        logger.error(f"Map search error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# AI Chatbot endpoints
@app.route('/api/chat/session', methods=['POST'])
def create_chat_session():
    """Create a new chat session"""
    try:
        user_id = None
        # Try to get user from token if provided
        token = request.headers.get('Authorization')
        if token:
            try:
                token = token.split(' ')[1]  # Remove 'Bearer ' prefix
                data = jwt.decode(token, app.secret_key, algorithms=['HS256'])
                user_id = data.get('user_id')
            except:
                pass  # Anonymous session
        
        session_id = str(uuid.uuid4())
        
        query = """
        INSERT INTO chat_sessions (user_id, session_id)
        VALUES (%s, %s)
        """
        
        result = db_manager.execute_query(query, (user_id, session_id))
        
        if result:
            return jsonify({'session_id': session_id}), 201
        else:
            return jsonify({'error': 'Failed to create chat session'}), 500
            
    except Exception as e:
        logger.error(f"Create chat session error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/chat/message', methods=['POST'])
def send_chat_message():
    """Send a message in chat session"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        message_text = data.get('message')
        
        if not all([session_id, message_text]):
            return jsonify({'error': 'Session ID and message are required'}), 400
        
        # Save user message
        user_msg_query = """
        INSERT INTO chat_messages (session_id, message_type, message_text)
        VALUES (%s, %s, %s)
        """
        
        db_manager.execute_query(user_msg_query, (session_id, 'user', message_text))
        
        # Generate AI response (simple rule-based for now)
        ai_response = generate_ai_response(message_text)
        
        # Save AI response
        ai_msg_query = """
        INSERT INTO chat_messages (session_id, message_type, message_text)
        VALUES (%s, %s, %s)
        """
        
        db_manager.execute_query(ai_msg_query, (session_id, 'assistant', ai_response))
        
        return jsonify({
            'response': ai_response,
            'session_id': session_id
        }), 200
        
    except Exception as e:
        logger.error(f"Send chat message error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/chat/history/<session_id>', methods=['GET'])
def get_chat_history(session_id):
    """Get chat history for a session"""
    try:
        query = """
        SELECT message_type, message_text, timestamp
        FROM chat_messages
        WHERE session_id = %s
        ORDER BY timestamp ASC
        """
        
        messages = db_manager.execute_query(query, (session_id,), fetch=True)
        
        return jsonify({'messages': messages or []}), 200
        
    except Exception as e:
        logger.error(f"Get chat history error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def generate_ai_response(message):
    """Generate AI response based on user message"""
    message_lower = message.lower()
    
    # Simple rule-based responses
    if any(word in message_lower for word in ['hello', 'hi', 'hey']):
        return "Hello! I'm your Easy Fly AI Assistant. How can I help you today?"
    elif any(word in message_lower for word in ['gate', 'where']):
        return "To find a specific gate, please use our interactive map. You can search for gate numbers like 'Gate A5' or 'Gate B12'. All gates are clearly marked on the airport map."
    elif any(word in message_lower for word in ['flight', 'status']):
        return "For flight status information, please visit our Flight Status page where you can search by flight number and date to get real-time updates."
    elif any(word in message_lower for word in ['emergency', 'help', 'urgent']):
        return "For emergencies, please contact: Security (044-2256-0551), Medical (044-2256-0552), or use the Emergency SOS button on our Emergency page."
    elif any(word in message_lower for word in ['check-in', 'checkin']):
        return "Check-in counters are located on the ground floor of both terminals. Terminal 1 has counters 1-20 for domestic flights, and Terminal 2 has international check-in counters."
    elif any(word in message_lower for word in ['baggage', 'luggage']):
        return "Domestic baggage claim is in Terminal 1 (Carousels 1-3), and international baggage claim is in Terminal 2. Check the displays for your specific flight's carousel number."
    elif any(word in message_lower for word in ['food', 'restaurant', 'eat']):
        return "Food courts are available on the first floor of Terminal 1, and there's a restaurant in Terminal 2. Coffee corners are located on the ground floor near check-in areas."
    elif any(word in message_lower for word in ['restroom', 'toilet', 'bathroom']):
        return "Restrooms are available on both ground and first floors in both terminals. Look for the blue restroom signs throughout the airport."
    elif any(word in message_lower for word in ['thank', 'thanks']):
        return "You're welcome! Is there anything else I can help you with? I'm here to make your airport experience easier."
    else:
        return "I can help you with airport navigation, flight information, emergency contacts, and general airport services. Please feel free to ask about gates, check-in, baggage claim, food courts, or any other airport facilities."

def get_sample_flight_data():
    """Generate sample flight data when database is not available"""
    from datetime import datetime, timedelta
    today = datetime.now().date()
    
    arrivals = [
        {
            'flight_number': 'AI 542',
            'airline': {'code': 'AI', 'name': 'Air India'},
            'from': 'Delhi (DEL)',
            'scheduled_departure': f'{today} 04:30:00',
            'scheduled_arrival': f'{today} 06:30:00',
            'status': 'Arrived' if datetime.now().hour > 6 else 'On Time',
            'departure_terminal': '3',
            'arrival_terminal': '1',
            'departure_gate': 'D5',
            'arrival_gate': 'A1',
            'baggage_claim': 'Carousel 1',
            'aircraft_type': 'A320'
        },
        {
            'flight_number': '6E 431',
            'airline': {'code': '6E', 'name': 'IndiGo'},
            'from': 'Chennai (MAA)',
            'scheduled_departure': f'{today} 06:30:00',
            'scheduled_arrival': f'{today} 07:15:00',
            'status': 'Arrived' if datetime.now().hour > 7 else 'On Time',
            'departure_terminal': '1',
            'arrival_terminal': '1',
            'departure_gate': 'C2',
            'arrival_gate': 'A2',
            'baggage_claim': 'Carousel 1',
            'aircraft_type': 'A320neo'
        },
        {
            'flight_number': 'UK 623',
            'airline': {'code': 'UK', 'name': 'Vistara'},
            'from': 'Bangalore (BLR)',
            'scheduled_departure': f'{today} 07:45:00',
            'scheduled_arrival': f'{today} 08:30:00',
            'status': 'Arrived' if datetime.now().hour > 8 else 'Delayed',
            'departure_terminal': '1',
            'arrival_terminal': '1',
            'departure_gate': 'B3',
            'arrival_gate': 'A3',
            'baggage_claim': 'Carousel 2',
            'aircraft_type': 'A321'
        },
        {
            'flight_number': 'EK 568',
            'airline': {'code': 'EK', 'name': 'Emirates'},
            'from': 'Dubai (DXB)',
            'scheduled_departure': f'{today} 10:45:00',
            'scheduled_arrival': f'{today} 12:20:00',
            'status': 'Scheduled',
            'departure_terminal': '3',
            'arrival_terminal': '2',
            'departure_gate': 'A12',
            'arrival_gate': 'B1',
            'baggage_claim': 'International Carousel',
            'aircraft_type': 'B777'
        },
        {
            'flight_number': 'AI 334',
            'airline': {'code': 'AI', 'name': 'Air India'},
            'from': 'Delhi (DEL)',
            'scheduled_departure': f'{today} 21:00:00',
            'scheduled_arrival': f'{today} 22:45:00',
            'status': 'Scheduled',
            'departure_terminal': '3',
            'arrival_terminal': '1',
            'departure_gate': 'D6',
            'arrival_gate': 'A4',
            'baggage_claim': 'Carousel 2',
            'aircraft_type': 'A320'
        }
    ]
    
    departures = [
        {
            'flight_number': 'AI 541',
            'airline': {'code': 'AI', 'name': 'Air India'},
            'to': 'Delhi (DEL)',
            'scheduled_departure': f'{today} 07:00:00',
            'scheduled_arrival': f'{today} 09:30:00',
            'status': 'Departed' if datetime.now().hour > 7 else 'Boarding',
            'departure_terminal': '1',
            'arrival_terminal': '3',
            'departure_gate': 'A1',
            'arrival_gate': 'D8',
            'aircraft_type': 'A320'
        },
        {
            'flight_number': 'EK 569',
            'airline': {'code': 'EK', 'name': 'Emirates'},
            'to': 'Dubai (DXB)',
            'scheduled_departure': f'{today} 13:20:00',
            'scheduled_arrival': f'{today} 16:45:00',
            'status': 'Boarding' if datetime.now().hour >= 12 else 'Scheduled',
            'departure_terminal': '2',
            'arrival_terminal': '3',
            'departure_gate': 'B1',
            'arrival_gate': 'A13',
            'aircraft_type': 'B777'
        },
        {
            'flight_number': 'SG 446',
            'airline': {'code': 'SG', 'name': 'SpiceJet'},
            'to': 'Chennai (MAA)',
            'scheduled_departure': f'{today} 20:30:00',
            'scheduled_arrival': f'{today} 21:15:00',
            'status': 'Scheduled',
            'departure_terminal': '1',
            'arrival_terminal': '1',
            'departure_gate': 'A1',
            'arrival_gate': 'C4',
            'aircraft_type': 'B737'
        },
        {
            'flight_number': 'EK 571',
            'airline': {'code': 'EK', 'name': 'Emirates'},
            'to': 'Dubai (DXB)',
            'scheduled_departure': f'{today} 23:30:00',
            'scheduled_arrival': f'{today + timedelta(days=1)} 03:00:00',
            'status': 'Scheduled',
            'departure_terminal': '2',
            'arrival_terminal': '3',
            'departure_gate': 'B1',
            'arrival_gate': 'A15',
            'aircraft_type': 'B777'
        }
    ]
    
    return {'arrivals': arrivals, 'departures': departures}

# Flight status endpoints
@app.route('/api/flights/status', methods=['GET'])
def get_flight_status():
    """Get flight status by flight number and date"""
    try:
        flight_number = request.args.get('flight_number')
        departure_date = request.args.get('departure_date')
        
        if not flight_number:
            return jsonify({'error': 'Flight number is required'}), 400
        
        try:
            # Try database first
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
            
            if flight:
                # Format database response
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
        
        except Exception as db_error:
            logger.warning(f"Database query failed: {db_error}")
        
        # Fallback to sample data
        sample_data = get_sample_flight_data()
        all_flights = sample_data['arrivals'] + sample_data['departures']
        
        flight = next((f for f in all_flights if f['flight_number'] == flight_number), None)
        
        if not flight:
            return jsonify({'error': 'Flight not found'}), 404
            
        return jsonify(flight), 200
        
    except Exception as e:
        logger.error(f"Flight status error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/search', methods=['GET'])
def search_flights():
    """Search flights by various criteria"""
    try:
        departure_code = request.args.get('departure')
        arrival_code = request.args.get('arrival')
        date = request.args.get('date')
        
        try:
            # Try database first
            query = """
            SELECT f.*, 
                   ai.airline_name, ai.airline_code,
                   dep.airport_name as departure_airport, dep.airport_code as departure_code,
                   arr.airport_name as arrival_airport, arr.airport_code as arrival_code
            FROM flights f
            JOIN airlines ai ON f.airline_id = ai.id
            JOIN airports dep ON f.departure_airport_id = dep.id
            JOIN airports arr ON f.arrival_airport_id = arr.id
            WHERE 1=1
            """
            params = []
            
            if departure_code:
                query += " AND dep.airport_code = %s"
                params.append(departure_code)
            
            if arrival_code:
                query += " AND arr.airport_code = %s"
                params.append(arrival_code)
                
            if date:
                query += " AND DATE(f.scheduled_departure) = %s"
                params.append(date)
            
            query += " ORDER BY f.scheduled_departure"
            
            flights = db_manager.execute_query(query, params, fetch=True)
            
            if flights:
                # Format database response
                result = []
                for flight in flights:
                    result.append({
                        'flight_number': flight['flight_number'],
                        'airline': {
                            'code': flight['airline_code'],
                            'name': flight['airline_name']
                        },
                        'route': f"{flight['departure_airport']} ({flight['departure_code']}) to {flight['arrival_airport']} ({flight['arrival_code']})",
                        'departure': {
                            'scheduled': flight['scheduled_departure'].isoformat(),
                            'estimated': flight['estimated_departure'].isoformat() if flight['estimated_departure'] else flight['scheduled_departure'].isoformat(),
                            'terminal': flight['departure_terminal'],
                            'gate': flight['departure_gate']
                        },
                        'arrival': {
                            'scheduled': flight['scheduled_arrival'].isoformat(),
                            'estimated': flight['estimated_arrival'].isoformat() if flight['estimated_arrival'] else flight['scheduled_arrival'].isoformat(),
                            'terminal': flight['arrival_terminal'],
                            'baggage_claim': flight['baggage_claim']
                        },
                        'status': flight['status']
                    })
                return jsonify({'flights': result}), 200
        
        except Exception as db_error:
            logger.warning(f"Database search failed: {db_error}")
        
        # Fallback to sample data
        sample_data = get_sample_flight_data()
        flights = []
        
        # Filter based on criteria
        if arrival_code == 'CJB':  # Arrivals to Coimbatore
            flights = sample_data['arrivals']
        elif departure_code == 'CJB':  # Departures from Coimbatore
            flights = sample_data['departures']
        else:
            flights = sample_data['arrivals'] + sample_data['departures']
        
        return jsonify({'flights': flights}), 200
        
    except Exception as e:
        logger.error(f"Flight search error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/arrivals', methods=['GET'])
def get_arrivals():
    """Get all arrivals to Coimbatore"""
    try:
        sample_data = get_sample_flight_data()
        return jsonify({'flights': sample_data['arrivals']}), 200
    except Exception as e:
        logger.error(f"Arrivals error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/departures', methods=['GET'])
def get_departures():
    """Get all departures from Coimbatore"""
    try:
        sample_data = get_sample_flight_data()
        return jsonify({'flights': sample_data['departures']}), 200
    except Exception as e:
        logger.error(f"Departures error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
