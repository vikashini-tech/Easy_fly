#!/usr/bin/env python3
"""
Easy Fly Airport Management System - Project Runner
This script handles the complete setup and launch of the project.
"""

import subprocess
import sys
import os
import time
import webbrowser
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_mysql_connection():
    """Check if MySQL server is running and accessible"""
    try:
        connection = mysql.connector.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '')
        )
        connection.close()
        return True
    except Error:
        return False

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False

def initialize_database():
    """Initialize the database"""
    print("🗄️  Initializing database...")
    try:
        subprocess.check_call([sys.executable, "init_database.py"])
        print("✓ Database initialized successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to initialize database: {e}")
        return False

def start_flask_app():
    """Start the Flask application"""
    print("🚀 Starting Flask application...")
    try:
        # Start Flask app in background
        import app
        print("✓ Flask application is running")
        print("📍 Server URL: http://127.0.0.1:5000")
        print("🌐 Frontend URL: http://127.0.0.1:5000 (or open index.html)")
        
        # Open browser to login page
        time.sleep(2)
        try:
            # Try to open the login page directly
            webbrowser.open('file://' + os.path.abspath('login.html'))
        except:
            print("💡 Please open login.html in your browser to start using the application")
        
        # Run the Flask app
        app.app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
        
        return True
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
        return True
    except Exception as e:
        print(f"✗ Failed to start Flask application: {e}")
        return False

def display_project_info():
    """Display project information and instructions"""
    print("🎯 Easy Fly Airport Management System")
    print("=" * 60)
    print("📋 Project Features:")
    print("  • User Authentication (Login/Registration)")
    print("  • Flight Status Tracking")
    print("  • Interactive Airport Map")
    print("  • Emergency Services")
    print("  • AI Chatbot Assistant")
    print("  • MySQL Database Integration")
    print()
    print("🔑 Default Login Credentials:")
    print("  Username: admin | Password: admin123")
    print("  Username: testuser | Password: password123")
    print()
    print("📱 How to use:")
    print("  1. Open login.html in your browser")
    print("  2. Login with the credentials above")
    print("  3. Explore all features through the navigation")
    print()

def main():
    """Main project runner"""
    os.system('cls' if os.name == 'nt' else 'clear')  # Clear screen
    
    display_project_info()
    
    # Step 1: Check MySQL
    print("1️⃣  Checking MySQL connection...")
    if not check_mysql_connection():
        print("✗ MySQL server is not accessible!")
        print("   Please make sure MySQL is installed and running.")
        print("   Default connection: localhost:3306, user: root, password: (empty)")
        return False
    print("✓ MySQL connection successful")
    
    # Step 2: Install requirements
    print("\n2️⃣  Installing requirements...")
    if not install_requirements():
        print("   Please run 'pip install -r requirements.txt' manually")
        return False
    
    # Step 3: Initialize database
    print("\n3️⃣  Setting up database...")
    if not initialize_database():
        return False
    
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("🎉 Ready to launch the application!")
    
    # Ask user if they want to start the server
    response = input("\n▶️  Start the Flask server now? (y/n): ").lower().strip()
    if response in ['y', 'yes', '']:
        print("\n4️⃣  Starting application server...")
        start_flask_app()
    else:
        print("\n💡 To start the server later, run:")
        print("   python app.py")
        print("\n📝 Then open login.html in your browser")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n⏹️  Setup cancelled by user")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        print("Please check the error and try again")
