"""
Database setup script for Easy Fly Airport Management System
Creates database, tables, and populates with sample data
"""

import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Database configuration
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
DB_NAME = os.environ.get('DB_NAME', 'easy_fly_db')

def create_database_connection(include_db=True):
    """Create database connection"""
    config = {
        'host': DB_HOST,
        'user': DB_USER,
        'password': DB_PASSWORD,
        'charset': 'utf8mb4'
    }
    
    if include_db:
        config['database'] = DB_NAME
    
    try:
        connection = mysql.connector.connect(**config)
        return connection
    except Error as e:
        logger.error(f"Database connection error: {e}")
        return None

def create_database():
    """Create the easy_fly_db database"""
    logger.info("Creating database...")
    
    connection = create_database_connection(include_db=False)
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        connection.commit()
        logger.info(f"Database '{DB_NAME}' created successfully")
        return True
    except Error as e:
        logger.error(f"Database creation error: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def execute_sql_file():
    """Execute the SQL schema file"""
    logger.info("Executing database schema...")
    
    # Read the SQL file
    try:
        with open('database_schema.sql', 'r', encoding='utf-8') as f:
            sql_content = f.read()
    except FileNotFoundError:
        logger.error("database_schema.sql file not found")
        return False
    
    connection = create_database_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # Split SQL content into individual statements
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement.upper().startswith(('CREATE', 'INSERT', 'USE', 'DROP', 'ALTER')):
                try:
                    cursor.execute(statement)
                    connection.commit()
                except Error as e:
                    # Skip errors for statements that might already exist
                    if "already exists" not in str(e).lower() and "duplicate entry" not in str(e).lower():
                        logger.warning(f"SQL execution warning: {e}")
        
        logger.info("Database schema executed successfully")
        return True
        
    except Error as e:
        logger.error(f"SQL execution error: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def verify_database_setup():
    """Verify that database setup was successful"""
    logger.info("Verifying database setup...")
    
    connection = create_database_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # Check if key tables exist
        tables_to_check = ['users', 'flights', 'airlines', 'airports', 'emergency_contacts', 
                          'chat_sessions', 'map_terminals', 'map_locations']
        
        for table in tables_to_check:
            cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
            result = cursor.fetchone()
            logger.info(f"Table '{table}': {result[0]} rows")
        
        logger.info("Database verification completed successfully")
        return True
        
    except Error as e:
        logger.error(f"Database verification error: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def test_api_connection():
    """Test if the Flask API can connect to the database"""
    logger.info("Testing API database connection...")
    
    try:
        # Import the database manager from our app
        from server import db_manager
        
        # Test a simple query
        result = db_manager.execute_query("SELECT 1 as test", fetch_one=True)
        
        if result and result.get('test') == 1:
            logger.info("API database connection test successful")
            return True
        else:
            logger.error("API database connection test failed")
            return False
            
    except Exception as e:
        logger.error(f"API connection test error: {e}")
        return False

def main():
    """Main setup function"""
    print("🛫 Easy Fly Database Setup")
    print("=" * 40)
    
    # Step 1: Create database
    print("\\n1. Creating database...")
    if not create_database():
        print("❌ Failed to create database")
        return False
    print("✅ Database created")
    
    # Step 2: Execute schema
    print("\\n2. Setting up database schema...")
    if not execute_sql_file():
        print("❌ Failed to setup database schema")
        return False
    print("✅ Database schema setup complete")
    
    # Step 3: Verify setup
    print("\\n3. Verifying database setup...")
    if not verify_database_setup():
        print("❌ Database verification failed")
        return False
    print("✅ Database verification successful")
    
    # Step 4: Test API connection
    print("\\n4. Testing API database connection...")
    if not test_api_connection():
        print("❌ API connection test failed")
        return False
    print("✅ API connection test successful")
    
    print("\\n" + "=" * 40)
    print("🎉 Database setup completed successfully!")
    print("\\nNext steps:")
    print("1. Start the server: python server.py")
    print("2. Test the API: curl http://localhost:5000/")
    print("3. Open your HTML files in a web browser")
    print("\\nSample test user created:")
    print("  Username: testuser")
    print("  Email: test@example.com") 
    print("  Password: password123")
    
    return True

def create_test_user():
    """Create a test user for development"""
    logger.info("Creating test user...")
    
    connection = create_database_connection()
    if not connection:
        return False
    
    try:
        from werkzeug.security import generate_password_hash
        
        cursor = connection.cursor()
        
        # Check if test user already exists
        cursor.execute("SELECT id FROM users WHERE username = 'testuser' OR email = 'test@example.com'")
        existing_user = cursor.fetchone()
        
        if not existing_user:
            password_hash = generate_password_hash('password123')
            
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, ('testuser', 'test@example.com', password_hash, 'Test User', '+91-9999999999'))
            
            connection.commit()
            logger.info("Test user created successfully")
        else:
            logger.info("Test user already exists")
        
        return True
        
    except Error as e:
        logger.error(f"Test user creation error: {e}")
        return False
    except ImportError:
        logger.warning("Werkzeug not available for test user creation")
        return True
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == '__main__':
    try:
        success = main()
        if success:
            create_test_user()
    except KeyboardInterrupt:
        print("\\n\\nSetup interrupted by user")
    except Exception as e:
        print(f"\\n❌ Setup failed with error: {e}")
        logger.error(f"Setup error: {e}")
    
    print("\\nSetup complete. Press Enter to exit...")
    input()
