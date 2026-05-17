#!/usr/bin/env python3
"""
Database Initialization Script for Easy Fly Airport Management System
This script creates the database, tables, and populates them with sample data.
"""

import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash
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
    'collation': 'utf8mb4_unicode_ci'
}

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect without specifying database
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        connection.commit()
        
        print(f"✓ Database '{DB_CONFIG['database']}' created successfully")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"✗ Error creating database: {e}")
        return False
    
    return True

def execute_schema():
    """Execute the database schema"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Read and execute schema file
        with open('database_schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # Split statements and execute
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement.upper().startswith(('CREATE', 'INSERT', 'USE')):
                cursor.execute(statement)
        
        connection.commit()
        print("✓ Database schema executed successfully")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"✗ Error executing schema: {e}")
        return False
    except FileNotFoundError:
        print("✗ database_schema.sql file not found")
        return False
    
    return True

def add_sample_users():
    """Add sample users for testing"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Sample users
        users = [
            ('admin', 'admin@easyflyairport.com', 'admin123', 'Administrator', '+91-9876543210'),
            ('testuser', 'user@example.com', 'password123', 'Test User', '+91-9876543211'),
            ('johndoe', 'john.doe@email.com', 'john123', 'John Doe', '+91-9876543212'),
            ('janesmith', 'jane.smith@email.com', 'jane123', 'Jane Smith', '+91-9876543213')
        ]
        
        for username, email, password, full_name, phone in users:
            password_hash = generate_password_hash(password)
            
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE username = %s OR email = %s", (username, email))
            if cursor.fetchone():
                print(f"  • User {username} already exists, skipping...")
                continue
            
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, full_name, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, email, password_hash, full_name, phone))
            
            print(f"  • Added user: {username} ({email})")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("✓ Sample users added successfully")
        
    except Error as e:
        print(f"✗ Error adding sample users: {e}")
        return False
    
    return True

def test_connection():
    """Test database connection and verify data"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Test queries
        test_queries = [
            ("SELECT COUNT(*) FROM users", "Users"),
            ("SELECT COUNT(*) FROM airlines", "Airlines"),
            ("SELECT COUNT(*) FROM airports", "Airports"),
            ("SELECT COUNT(*) FROM flights", "Flights"),
            ("SELECT COUNT(*) FROM emergency_contacts", "Emergency Contacts"),
            ("SELECT COUNT(*) FROM map_terminals", "Map Terminals"),
            ("SELECT COUNT(*) FROM map_locations", "Map Locations")
        ]
        
        print("\nDatabase verification:")
        for query, table_name in test_queries:
            cursor.execute(query)
            count = cursor.fetchone()[0]
            print(f"  • {table_name}: {count} records")
        
        cursor.close()
        connection.close()
        
        print("✓ Database connection test successful")
        
    except Error as e:
        print(f"✗ Database connection test failed: {e}")
        return False
    
    return True

def main():
    """Main initialization function"""
    print("🚀 Easy Fly Database Initialization")
    print("=" * 50)
    
    # Step 1: Create database
    print("\n1. Creating database...")
    if not create_database():
        return False
    
    # Step 2: Execute schema
    print("\n2. Executing database schema...")
    if not execute_schema():
        return False
    
    # Step 3: Add sample users
    print("\n3. Adding sample users...")
    if not add_sample_users():
        return False
    
    # Step 4: Test connection
    print("\n4. Testing database connection...")
    if not test_connection():
        return False
    
    print("\n" + "=" * 50)
    print("✅ Database initialization completed successfully!")
    print("\nYou can now run the Flask application with:")
    print("  python app.py")
    print("\nDefault login credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\n  Username: testuser") 
    print("  Password: password123")

if __name__ == '__main__':
    main()
