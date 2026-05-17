"""
Database connection and utility functions for Easy Fly Backend
"""

import mysql.connector
from mysql.connector import Error
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'database': os.environ.get('DB_NAME', 'easy_fly_db'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci',
    'autocommit': False
}

logger = logging.getLogger(__name__)

class DatabaseConnection:
    """Database connection context manager"""
    
    def __init__(self, config=DB_CONFIG):
        self.config = config
        self.connection = None
        self.cursor = None
    
    def __enter__(self):
        try:
            self.connection = mysql.connector.connect(**self.config)
            self.cursor = self.connection.cursor(dictionary=True)
            return self
        except Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            if exc_type is None:
                self.connection.commit()
            else:
                self.connection.rollback()
            self.connection.close()
    
    def execute(self, query, params=None):
        """Execute a query"""
        self.cursor.execute(query, params or ())
        return self.cursor
    
    def fetchone(self):
        """Fetch one result"""
        return self.cursor.fetchone()
    
    def fetchall(self):
        """Fetch all results"""
        return self.cursor.fetchall()
    
    def commit(self):
        """Commit transaction"""
        self.connection.commit()
    
    def rollback(self):
        """Rollback transaction"""
        self.connection.rollback()

def init_database():
    """Initialize database with schema"""
    try:
        # First, create the database if it doesn't exist
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        connection.commit()
        cursor.close()
        connection.close()
        
        logger.info("Database created successfully")
        
        # Now execute the schema
        with DatabaseConnection() as db:
            with open('database_schema.sql', 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Split and execute statements
            statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
            
            for statement in statements:
                if statement.upper().startswith(('CREATE', 'INSERT', 'USE')):
                    db.execute(statement)
            
            db.commit()
            logger.info("Database schema initialized successfully")
            
        return True
        
    except Error as e:
        logger.error(f"Database initialization error: {e}")
        return False
    except FileNotFoundError:
        logger.error("database_schema.sql file not found")
        return False

def test_connection():
    """Test database connection"""
    try:
        with DatabaseConnection() as db:
            db.execute("SELECT 1")
            result = db.fetchone()
            if result:
                logger.info("Database connection test successful")
                return True
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False

def get_user_by_credentials(username_or_email, password_hash):
    """Get user by login credentials"""
    try:
        with DatabaseConnection() as db:
            db.execute("""
                SELECT id, username, email, password_hash, full_name, is_active 
                FROM users 
                WHERE (username = %s OR email = %s) AND is_active = TRUE
            """, (username_or_email, username_or_email))
            return db.fetchone()
    except Exception as e:
        logger.error(f"Get user error: {e}")
        return None

def create_user(username, email, password_hash, full_name=None, phone=None):
    """Create a new user"""
    try:
        with DatabaseConnection() as db:
            db.execute("""
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, email, password_hash, full_name, phone))
            db.commit()
            return True
    except Exception as e:
        logger.error(f"Create user error: {e}")
        return False

def get_flight_by_number_and_date(flight_number, departure_date=None):
    """Get flight information by flight number and optional date"""
    try:
        with DatabaseConnection() as db:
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
            
            db.execute(query, params)
            return db.fetchone()
    except Exception as e:
        logger.error(f"Get flight error: {e}")
        return None

def log_emergency_incident(user_id, incident_type, description, location, contact_phone, priority='Medium'):
    """Log an emergency incident"""
    try:
        with DatabaseConnection() as db:
            db.execute("""
                INSERT INTO emergency_incidents (user_id, incident_type, description, location, 
                                               contact_phone, priority)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (user_id, incident_type, description, location, contact_phone, priority))
            db.commit()
            return True
    except Exception as e:
        logger.error(f"Log emergency error: {e}")
        return False

def create_chat_session(user_id=None):
    """Create a new chat session"""
    try:
        session_id = str(uuid.uuid4())
        with DatabaseConnection() as db:
            db.execute("""
                INSERT INTO chat_sessions (user_id, session_id)
                VALUES (%s, %s)
            """, (user_id, session_id))
            db.commit()
            return session_id
    except Exception as e:
        logger.error(f"Create chat session error: {e}")
        return None

def save_chat_message(session_id, message_type, message_text):
    """Save a chat message"""
    try:
        with DatabaseConnection() as db:
            db.execute("""
                INSERT INTO chat_messages (session_id, message_type, message_text)
                VALUES (%s, %s, %s)
            """, (session_id, message_type, message_text))
            db.commit()
            return True
    except Exception as e:
        logger.error(f"Save chat message error: {e}")
        return False

if __name__ == '__main__':
    # Test database initialization
    print("Testing database connection...")
    if test_connection():
        print("✓ Database connection successful")
    else:
        print("✗ Database connection failed")
        print("Initializing database...")
        if init_database():
            print("✓ Database initialized successfully")
        else:
            print("✗ Database initialization failed")
