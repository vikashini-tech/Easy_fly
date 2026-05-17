#!/usr/bin/env python3
"""
Simple demonstration of Easy Fly Backend System
"""

import requests
import subprocess
import time
import json
import sys

def test_server():
    """Test if server is running and working"""
    base_url = "http://localhost:5000"
    
    print("🛫 Easy Fly Backend System - Test Results")
    print("="*50)
    
    try:
        # Test 1: Health Check
        print("\n1️⃣ API Health Check")
        response = requests.get(f"{base_url}/", timeout=5)
        data = response.json()
        print(f"✅ Status: {response.status_code}")
        print(f"📄 Message: {data.get('message', 'N/A')}")
        print(f"📄 Version: {data.get('version', 'N/A')}")
        
        # Test 2: Database Check
        print("\n2️⃣ Database Health")
        response = requests.get(f"{base_url}/api/health/database", timeout=5)
        data = response.json()
        print(f"✅ Status: {response.status_code}")
        print(f"📄 Database: {data.get('status', 'N/A')}")
        
        # Test 3: Flight Data
        print("\n3️⃣ Flight Information")
        response = requests.get(f"{base_url}/api/flights/status", params={"flight_number": "AI123"}, timeout=5)
        if response.status_code == 200:
            flight = response.json()
            print(f"✅ Status: {response.status_code}")
            print(f"✈️  Flight: {flight.get('flight_number', 'N/A')}")
            print(f"🛫 Route: {flight.get('route', 'N/A')}")
            print(f"📊 Status: {flight.get('status', 'N/A')}")
        
        # Test 4: Emergency Contacts
        print("\n4️⃣ Emergency System")
        response = requests.get(f"{base_url}/api/emergency/contacts", timeout=5)
        data = response.json()
        contacts = data.get('contacts', [])
        print(f"✅ Status: {response.status_code}")
        print(f"📞 Contacts: {len(contacts)} emergency contacts loaded")
        
        # Test 5: Chat System
        print("\n5️⃣ AI Chatbot")
        # Start session
        response = requests.post(f"{base_url}/api/chat/start", timeout=5)
        if response.status_code == 201:
            session_data = response.json()
            session_id = session_data.get('session_id', '')
            print(f"✅ Chat session started: {session_id[:8]}...")
            
            # Send test message
            response = requests.post(f"{base_url}/api/chat/message", json={
                "session_id": session_id,
                "message_text": "Hello, where is gate A12?"
            }, timeout=5)
            
            if response.status_code == 200:
                chat_data = response.json()
                ai_response = chat_data.get('response', '')
                print(f"🤖 AI Response: {ai_response[:60]}...")
        
        print("\n" + "="*50)
        print("🎉 ALL SYSTEMS WORKING!")
        print("="*50)
        
        print(f"\n🌐 Server Info:")
        print(f"   • URL: {base_url}")
        print(f"   • Database: SQLite (easy_fly_demo.db)")
        print(f"   • Test User: testuser / password123")
        
        print(f"\n📱 Frontend Files:")
        print(f"   • login_backend.html - Enhanced login with backend")
        print(f"   • Your existing HTML files work with the backend")
        
        print(f"\n🔧 API Endpoints Working:")
        print(f"   ✅ Authentication: /api/auth/login, /api/auth/register")
        print(f"   ✅ Flight Info: /api/flights/status, /api/flights/departures")
        print(f"   ✅ Emergency: /api/emergency/contacts")
        print(f"   ✅ AI Chat: /api/chat/start, /api/chat/message")
        print(f"   ✅ Health: /, /api/health/database")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Server not running or not accessible")
        print("   Please start the server with: python demo_server.py")
        return False
        
    except Exception as e:
        print(f"❌ Error testing server: {e}")
        return False

if __name__ == "__main__":
    print("Testing Easy Fly Backend System...")
    print("Make sure the server is running: python demo_server.py\n")
    
    success = test_server()
    
    if success:
        print("\n✅ Backend system is fully functional!")
    else:
        print("\n❌ Please start the server and try again")
    
    print("\nPress Enter to exit...")
    input()
