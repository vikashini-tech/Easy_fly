"""
Additional API routes for Easy Fly Backend
Emergency, Chatbot, and Map API endpoints
"""

from flask import request, jsonify
import uuid
import datetime
import json
from app import app, db_manager, token_required, logger

# Emergency System APIs
@app.route('/api/emergency/contacts', methods=['GET'])
def get_emergency_contacts():
    """Get all active emergency contacts"""
    try:
        contacts = db_manager.execute_query("""
            SELECT contact_type, phone_number, department, location
            FROM emergency_contacts 
            WHERE is_active = TRUE
            ORDER BY contact_type
        """, fetch=True)
        
        return jsonify({'contacts': contacts or []}), 200
        
    except Exception as e:
        logger.error(f"Emergency contacts error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/emergency/report', methods=['POST'])
def report_emergency():
    """Report an emergency incident"""
    try:
        data = request.get_json()
        incident_type = data.get('incident_type')
        description = data.get('description')
        location = data.get('location')
        contact_phone = data.get('contact_phone')
        priority = data.get('priority', 'Medium')
        
        # Get user ID from token if provided
        user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                token = token.split(' ')[1]
                import jwt
                data_token = jwt.decode(token, app.secret_key, algorithms=['HS256'])
                user_id = data_token['user_id']
            except:
                pass  # Continue without user ID if token is invalid
        
        if not incident_type:
            return jsonify({'error': 'Incident type is required'}), 400
        
        query = """
        INSERT INTO emergency_incidents (user_id, incident_type, description, location, 
                                       contact_phone, priority)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        result = db_manager.execute_query(
            query,
            (user_id, incident_type, description, location, contact_phone, priority)
        )
        
        if result:
            return jsonify({'message': 'Emergency reported successfully', 'incident_id': result}), 201
        else:
            return jsonify({'error': 'Failed to report emergency'}), 500
            
    except Exception as e:
        logger.error(f"Emergency report error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/emergency/incidents', methods=['GET'])
@token_required
def get_user_incidents(current_user_id):
    """Get user's emergency incidents"""
    try:
        incidents = db_manager.execute_query("""
            SELECT id, incident_type, description, location, status, priority, created_at
            FROM emergency_incidents 
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (current_user_id,), fetch=True)
        
        return jsonify({'incidents': incidents or []}), 200
        
    except Exception as e:
        logger.error(f"Get incidents error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# AI Chatbot APIs
@app.route('/api/chat/start', methods=['POST'])
def start_chat_session():
    """Start a new chat session"""
    try:
        session_id = str(uuid.uuid4())
        
        # Get user ID from token if provided
        user_id = None
        token = request.headers.get('Authorization')
        if token:
            try:
                token = token.split(' ')[1]
                import jwt
                data_token = jwt.decode(token, app.secret_key, algorithms=['HS256'])
                user_id = data_token['user_id']
            except:
                pass
        
        query = """
        INSERT INTO chat_sessions (user_id, session_id)
        VALUES (%s, %s)
        """
        
        result = db_manager.execute_query(query, (user_id, session_id))
        
        if result:
            return jsonify({
                'session_id': session_id,
                'message': 'Chat session started'
            }), 201
        else:
            return jsonify({'error': 'Failed to start chat session'}), 500
            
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
        
        # Store user message
        db_manager.execute_query("""
            INSERT INTO chat_messages (session_id, message_type, message_text)
            VALUES (%s, 'user', %s)
        """, (session_id, message_text))
        
        # Generate AI response (simple rule-based for now)
        ai_response = generate_ai_response(message_text)
        
        # Store AI response
        db_manager.execute_query("""
            INSERT INTO chat_messages (session_id, message_type, message_text)
            VALUES (%s, 'assistant', %s)
        """, (session_id, ai_response))
        
        return jsonify({
            'response': ai_response,
            'session_id': session_id
        }), 200
        
    except Exception as e:
        logger.error(f"Chat message error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def generate_ai_response(message_text):
    """Generate AI response based on message text"""
    message_lower = message_text.lower()
    
    # Flight-related queries
    if 'flight' in message_lower and ('status' in message_lower or 'time' in message_lower):
        return "I can help you check flight status! Please provide your flight number and departure date, or visit the Flight Status page for detailed information."
    
    # Gate-related queries
    elif 'gate' in message_lower:
        if any(gate in message_lower for gate in ['a12', 'a 12']):
            return "Gate A12 is located in Terminal 1, First Floor, near the Food Court. You can find it on the interactive airport map."
        elif any(gate in message_lower for gate in ['b07', 'b 07']):
            return "Gate B07 is in Terminal 2, Ground Floor. Follow the signs for 'Gates B'."
        else:
            return "Please specify the gate number you're looking for. I can provide directions to specific gates."
    
    # Baggage-related queries
    elif 'baggage' in message_lower or 'luggage' in message_lower:
        if 'allowance' in message_lower:
            return "Baggage allowance varies by airline and ticket class. Please check with your specific airline or refer to your ticket details. Generally, liquids in carry-on must be 100ml or less."
        elif 'lost' in message_lower:
            return "If you have lost luggage, please contact the Lost & Found department at 044-2256-0554 or visit their counter in the arrivals hall."
        else:
            return "For baggage-related queries, you can contact Lost & Found at 044-2256-0554. Baggage claim locations are shown on flight status information."
    
    # Security-related queries
    elif 'security' in message_lower:
        return "During security check, you need to remove laptops, large electronics, liquids (max 100ml each in a clear bag), jackets, belts, and metal objects. Have your boarding pass and ID ready."
    
    # Check-in queries
    elif 'check' in message_lower and 'in' in message_lower:
        return "You can check-in at your airline's counter, use self-service kiosks, or check-in online if your airline offers it. For domestic flights, arrive 2 hours early; for international flights, arrive 3 hours early."
    
    # Emergency queries
    elif 'emergency' in message_lower:
        return "For emergencies, call airport security at 044-2256-0551, medical services at 044-2256-0552, or use the SOS button on the Emergency page. Lost & Found can be reached at 044-2256-0554."
    
    # Greetings
    elif any(greeting in message_lower for greeting in ['hello', 'hi', 'hey']):
        return "Hello! I'm your Easy Fly AI Assistant. I can help you with airport navigation, flight information, emergency contacts, and general airport procedures. How can I assist you today?"
    
    # Thank you
    elif 'thank' in message_lower:
        return "You're welcome! Is there anything else I can help you with regarding your airport experience?"
    
    # Default response
    else:
        return "I'm here to help with airport navigation, flight information, and general airport procedures. You can ask me about gate locations, flight status, security procedures, or emergency contacts. How can I assist you?"

@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """Get chat history for a session"""
    try:
        session_id = request.args.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        messages = db_manager.execute_query("""
            SELECT message_type, message_text, timestamp
            FROM chat_messages 
            WHERE session_id = %s
            ORDER BY timestamp ASC
        """, (session_id,), fetch=True)
        
        return jsonify({'messages': messages or []}), 200
        
    except Exception as e:
        logger.error(f"Chat history error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Map APIs
@app.route('/api/map/terminals', methods=['GET'])
def get_terminals():
    """Get all active terminals"""
    try:
        terminals = db_manager.execute_query("""
            SELECT id, terminal_name, terminal_code
            FROM map_terminals 
            WHERE is_active = TRUE
            ORDER BY terminal_name
        """, fetch=True)
        
        return jsonify({'terminals': terminals or []}), 200
        
    except Exception as e:
        logger.error(f"Get terminals error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/map/locations', methods=['GET'])
def get_map_locations():
    """Get map locations by terminal and/or type"""
    try:
        terminal_id = request.args.get('terminal_id')
        location_type = request.args.get('location_type')
        floor_level = request.args.get('floor_level')
        
        query = """
        SELECT ml.*, mt.terminal_name, mt.terminal_code
        FROM map_locations ml
        JOIN map_terminals mt ON ml.terminal_id = mt.id
        WHERE ml.is_active = TRUE
        """
        params = []
        
        if terminal_id:
            query += " AND ml.terminal_id = %s"
            params.append(terminal_id)
        
        if location_type:
            query += " AND ml.location_type = %s"
            params.append(location_type)
            
        if floor_level is not None:
            query += " AND ml.floor_level = %s"
            params.append(floor_level)
        
        query += " ORDER BY ml.terminal_id, ml.floor_level, ml.location_name"
        
        locations = db_manager.execute_query(query, params, fetch=True)
        
        return jsonify({'locations': locations or []}), 200
        
    except Exception as e:
        logger.error(f"Get map locations error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/map/search', methods=['GET'])
def search_map_locations():
    """Search map locations by name or type"""
    try:
        search_term = request.args.get('q', '').strip()
        
        if not search_term:
            return jsonify({'error': 'Search term is required'}), 400
        
        query = """
        SELECT ml.*, mt.terminal_name, mt.terminal_code
        FROM map_locations ml
        JOIN map_terminals mt ON ml.terminal_id = mt.id
        WHERE ml.is_active = TRUE 
        AND (ml.location_name LIKE %s OR ml.description LIKE %s OR ml.location_type LIKE %s)
        ORDER BY ml.location_name
        """
        
        search_pattern = f"%{search_term}%"
        locations = db_manager.execute_query(
            query, 
            (search_pattern, search_pattern, search_pattern), 
            fetch=True
        )
        
        return jsonify({'locations': locations or []}), 200
        
    except Exception as e:
        logger.error(f"Search map locations error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/map/directions', methods=['POST'])
def get_directions():
    """Get directions between two locations"""
    try:
        data = request.get_json()
        from_location = data.get('from')
        to_location = data.get('to')
        
        if not from_location or not to_location:
            return jsonify({'error': 'From and to locations are required'}), 400
        
        # Find both locations
        from_loc = db_manager.execute_query("""
            SELECT ml.*, mt.terminal_name 
            FROM map_locations ml
            JOIN map_terminals mt ON ml.terminal_id = mt.id
            WHERE ml.location_name LIKE %s AND ml.is_active = TRUE
            LIMIT 1
        """, (f"%{from_location}%",), fetch_one=True)
        
        to_loc = db_manager.execute_query("""
            SELECT ml.*, mt.terminal_name 
            FROM map_locations ml
            JOIN map_terminals mt ON ml.terminal_id = mt.id
            WHERE ml.location_name LIKE %s AND ml.is_active = TRUE
            LIMIT 1
        """, (f"%{to_location}%",), fetch_one=True)
        
        if not from_loc or not to_loc:
            return jsonify({'error': 'One or both locations not found'}), 404
        
        # Generate simple directions
        directions = generate_directions(from_loc, to_loc)
        
        return jsonify({
            'from': from_loc,
            'to': to_loc,
            'directions': directions
        }), 200
        
    except Exception as e:
        logger.error(f"Directions error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def generate_directions(from_loc, to_loc):
    """Generate simple text directions between locations"""
    directions = []
    
    # Check if same terminal
    if from_loc['terminal_id'] == to_loc['terminal_id']:
        if from_loc['floor_level'] != to_loc['floor_level']:
            if to_loc['floor_level'] > from_loc['floor_level']:
                directions.append(f"Take the elevator or stairs up to Floor {to_loc['floor_level']}")
            else:
                directions.append(f"Take the elevator or stairs down to Floor {to_loc['floor_level']}")
        
        directions.append(f"Navigate to {to_loc['location_name']} in {to_loc['terminal_name']}")
    else:
        directions.append(f"Exit {from_loc['terminal_name']}")
        directions.append(f"Follow signs to {to_loc['terminal_name']}")
        if to_loc['floor_level'] != 0:
            directions.append(f"Take elevator to Floor {to_loc['floor_level']}")
        directions.append(f"Navigate to {to_loc['location_name']}")
    
    if to_loc['contact_info']:
        directions.append(f"Contact: {to_loc['contact_info']}")
    
    return directions

# Additional flight management APIs
@app.route('/api/flights/update', methods=['PUT'])
@token_required
def update_flight_status(current_user_id):
    """Update flight status (admin function)"""
    try:
        data = request.get_json()
        flight_id = data.get('flight_id')
        status = data.get('status')
        estimated_departure = data.get('estimated_departure')
        estimated_arrival = data.get('estimated_arrival')
        gate = data.get('gate')
        
        if not flight_id:
            return jsonify({'error': 'Flight ID is required'}), 400
        
        # Build update query dynamically
        update_fields = []
        params = []
        
        if status:
            update_fields.append("status = %s")
            params.append(status)
        
        if estimated_departure:
            update_fields.append("estimated_departure = %s")
            params.append(estimated_departure)
            
        if estimated_arrival:
            update_fields.append("estimated_arrival = %s")
            params.append(estimated_arrival)
            
        if gate:
            update_fields.append("departure_gate = %s")
            params.append(gate)
        
        if not update_fields:
            return jsonify({'error': 'No fields to update'}), 400
        
        params.append(flight_id)
        query = f"UPDATE flights SET {', '.join(update_fields)} WHERE id = %s"
        
        result = db_manager.execute_query(query, params)
        
        if result:
            return jsonify({'message': 'Flight updated successfully'}), 200
        else:
            return jsonify({'error': 'Flight update failed'}), 500
            
    except Exception as e:
        logger.error(f"Flight update error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/arrivals', methods=['GET'])
def get_arrivals():
    """Get arrival flights"""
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
        for flight in flights or []:
            result.append({
                'flight_number': flight['flight_number'],
                'airline': flight['airline_name'],
                'from': f"{flight['departure_airport']} ({flight['departure_code']})",
                'scheduled_arrival': flight['scheduled_arrival'].strftime('%H:%M'),
                'estimated_arrival': flight['estimated_arrival'].strftime('%H:%M') if flight['estimated_arrival'] else flight['scheduled_arrival'].strftime('%H:%M'),
                'terminal': flight['arrival_terminal'],
                'baggage_claim': flight['baggage_claim'],
                'status': flight['status']
            })
        
        return jsonify({'arrivals': result}), 200
        
    except Exception as e:
        logger.error(f"Arrivals error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/flights/departures', methods=['GET'])
def get_departures():
    """Get departure flights"""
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
        WHERE DATE(f.scheduled_departure) = %s
        ORDER BY f.scheduled_departure
        """
        
        flights = db_manager.execute_query(query, (date,), fetch=True)
        
        result = []
        for flight in flights or []:
            result.append({
                'flight_number': flight['flight_number'],
                'airline': flight['airline_name'],
                'to': f"{flight['arrival_airport']} ({flight['arrival_code']})",
                'scheduled_departure': flight['scheduled_departure'].strftime('%H:%M'),
                'estimated_departure': flight['estimated_departure'].strftime('%H:%M') if flight['estimated_departure'] else flight['scheduled_departure'].strftime('%H:%M'),
                'terminal': flight['departure_terminal'],
                'gate': flight['departure_gate'],
                'status': flight['status']
            })
        
        return jsonify({'departures': result}), 200
        
    except Exception as e:
        logger.error(f"Departures error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# User profile management
@app.route('/api/user/profile', methods=['GET'])
@token_required
def get_user_profile(current_user_id):
    """Get user profile"""
    try:
        user = db_manager.execute_query("""
            SELECT id, username, email, full_name, phone, created_at, last_login
            FROM users 
            WHERE id = %s AND is_active = TRUE
        """, (current_user_id,), fetch_one=True)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'user': user}), 200
        
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/user/profile', methods=['PUT'])
@token_required
def update_user_profile(current_user_id):
    """Update user profile"""
    try:
        data = request.get_json()
        full_name = data.get('full_name')
        phone = data.get('phone')
        
        update_fields = []
        params = []
        
        if full_name:
            update_fields.append("full_name = %s")
            params.append(full_name)
        
        if phone:
            update_fields.append("phone = %s")
            params.append(phone)
        
        if not update_fields:
            return jsonify({'error': 'No fields to update'}), 400
        
        params.append(current_user_id)
        query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = %s"
        
        result = db_manager.execute_query(query, params)
        
        if result:
            return jsonify({'message': 'Profile updated successfully'}), 200
        else:
            return jsonify({'error': 'Profile update failed'}), 500
            
    except Exception as e:
        logger.error(f"Update profile error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Database health check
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
