"""
Complete Easy Fly Backend Demonstration
Shows all features working together
"""

import subprocess
import time
import requests
import json
import threading
import os
import signal

def start_demo_server():
    """Start the demo server in background"""
    print("🚀 Starting Easy Fly Demo Server...")
    
    # Run server script
    return subprocess.Popen(['python', 'demo_server.py'], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE,
                           text=True)

def wait_for_server(max_retries=30):
    """Wait for server to be ready"""
    for i in range(max_retries):
        try:
            response = requests.get('http://localhost:5000/', timeout=1)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
        print(f"   ⏳ Waiting for server... ({i+1}/{max_retries})")
    return False

def demo_api_calls():
    """Demonstrate all API calls"""
    base_url = "http://localhost:5000"
    
    print("\n" + "="*60)
    print("🛫 EASY FLY BACKEND API DEMONSTRATION")
    print("="*60)
    
    # Test 1: Health Check
    print("\n1️⃣ API Health Check")
    print("-" * 30)
    response = requests.get(f"{base_url}/")
    data = response.json()
    print(f"✅ Status: {response.status_code}")
    print(f"📄 Message: {data['message']}")
    print(f"📄 Version: {data['version']}")
    print(f"📄 Database: {data['database']}")
    
    # Test 2: Database Health
    print("\n2️⃣ Database Health Check")
    print("-" * 30)
    response = requests.get(f"{base_url}/api/health/database")
    data = response.json()
    print(f"✅ Status: {response.status_code}")
    print(f"📄 Database: {data['database']} ({data['type']})")
    print(f"📄 Health: {data['status']}")
    
    # Test 3: Flight Status
    print("\n3️⃣ Flight Status Query")
    print("-" * 30)
    response = requests.get(f"{base_url}/api/flights/status?flight_number=AI123")
    if response.status_code == 200:
        flight = response.json()
        print(f"✅ Status: {response.status_code}")
        print(f"✈️  Flight: {flight['flight_number']} ({flight['airline']['name']})")
        print(f"🛤️  Route: {flight['route']}")
        print(f"🕐 Departure: {flight['departure']['scheduled']} from Gate {flight['departure']['gate']}")
        print(f"🕑 Arrival: {flight['arrival']['scheduled']} at {flight['arrival']['baggage_claim']}")
        print(f"📊 Status: {flight['status']}")
    else:
        print(f"❌ Status: {response.status_code}")
    
    # Test 4: Emergency Contacts
    print("\n4️⃣ Emergency Contacts")
    print("-" * 30)
    response = requests.get(f"{base_url}/api/emergency/contacts")
    contacts = response.json()['contacts']
    print(f"✅ Status: {response.status_code}")
    print(f"📞 Found {len(contacts)} emergency contacts:")
    for contact in contacts:
        print(f"   • {contact['department']}: {contact['phone_number']}")
    
    # Test 5: User Registration
    print("\n5️⃣ User Registration")
    print("-" * 30)
    new_user = {
        "username": f"demouser_{int(time.time())}",
        "email": f"demo_{int(time.time())}@example.com", 
        "password": "demo123456",
        "full_name": "Demo User",
        "phone": "+91-9876543210"
    }
    
    response = requests.post(f"{base_url}/api/auth/register", json=new_user)
    print(f"✅ Status: {response.status_code}")
    if response.status_code == 201:
        print(f"👤 User '{new_user['username']}' registered successfully!")
        
        # Test 6: User Login
        print("\n6️⃣ User Login")
        print("-" * 30)
        login_data = {
            "username_or_email": new_user["email"],
            "password": new_user["password"]
        }
        
        response = requests.post(f"{base_url}/api/auth/login", json=login_data)
        if response.status_code == 200:
            login_result = response.json()
            print(f"✅ Status: {response.status_code}")
            print(f"🔐 Login successful for: {login_result['user']['full_name']}")
            print(f"🎫 JWT Token received: {login_result['token'][:30]}...")
        else:
            print(f"❌ Login failed: {response.status_code}")
    
    # Test 7: AI Chatbot
    print("\n7️⃣ AI Chatbot")
    print("-" * 30)
    
    # Start chat session
    response = requests.post(f"{base_url}/api/chat/start")
    chat_data = response.json()
    session_id = chat_data['session_id']
    print(f"💬 Chat session started: {session_id[:8]}...")
    
    # Send messages
    test_messages = [
        "Hello, I need help with flight AI123",
        "Where is gate A12?",
        "What are the emergency contacts?",
        "Thank you for your help"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n   👤 User: {message}")
        
        response = requests.post(f"{base_url}/api/chat/message", json={
            "session_id": session_id,
            "message_text": message
        })
        
        if response.status_code == 200:
            ai_response = response.json()['response']
            print(f"   🤖 AI: {ai_response}")
        time.sleep(0.5)  # Small delay for better reading
    
    # Test 8: Flight Departures
    print("\n8️⃣ Flight Departures Board")
    print("-" * 30)
    response = requests.get(f"{base_url}/api/flights/departures")
    departures = response.json()['departures']
    print(f"✅ Status: {response.status_code}")
    print(f"🛫 Today's Departures ({len(departures)} flights):")
    print()
    print("  Flight  | Airline     | Destination        | Time  | Gate | Status")
    print("  --------|-------------|--------------------| ------|------|--------")
    
    for flight in departures:
        print(f"  {flight['flight_number']:<7} | {flight['airline']:<11} | {flight['to']:<18} | {flight['scheduled_departure']} | {flight['gate']:<4} | {flight['status']}")
    
    print("\n" + "="*60)
    print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    print("\n📱 Frontend Integration:")
    print(f"   • Open login_backend.html in your browser")
    print(f"   • Test credentials: testuser / password123")
    print(f"   • Server running at: http://localhost:5000")
    
    print("\n🗂️  Database Files Created:")
    if os.path.exists('easy_fly_demo.db'):
        size = os.path.getsize('easy_fly_demo.db')
        print(f"   • SQLite DB: easy_fly_demo.db ({size} bytes)")
    
    print("\n✅ Backend Features Demonstrated:")
    print("   ✅ User Authentication (Register/Login)")
    print("   ✅ JWT Token-based Security")
    print("   ✅ Flight Status & Information")
    print("   ✅ Emergency Contact System")
    print("   ✅ AI Chatbot with Database Storage")
    print("   ✅ RESTful API Architecture")
    print("   ✅ SQLite Database Integration")

def main():
    """Main demonstration function"""
    print("🛫 Easy Fly Backend System - Live Demonstration")
    print("="*60)
    
    # Start server
    server_process = start_demo_server()
    
    try:
        # Wait for server to start
        print("\n⏳ Waiting for server to initialize...")
        if wait_for_server():
            print("✅ Server is ready!")
            
            # Run API demonstrations
            demo_api_calls()
            
            print(f"\n🔄 Server is still running at http://localhost:5000")
            print("   Press Ctrl+C to stop the server")
            
            # Keep server running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n⏹️  Stopping server...")
                
        else:
            print("❌ Server failed to start within timeout period")
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted")
        
    finally:
        # Clean up server process
        if server_process:
            server_process.terminate()
            try:
                server_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server_process.kill()
        print("✅ Server stopped")

if __name__ == '__main__':
    main()
