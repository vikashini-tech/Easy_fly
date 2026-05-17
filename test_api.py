"""
Test script for Easy Fly Backend API
Tests all major endpoints to ensure functionality
"""

import requests
import json
import time
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test basic health check"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()['message']}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_database_health():
    """Test database connectivity"""
    print("\\nTesting database health...")
    try:
        response = requests.get(f"{BASE_URL}/api/health/database")
        data = response.json()
        print(f"✅ Database health: {data['status']}")
        return data['status'] == 'healthy'
    except Exception as e:
        print(f"❌ Database health check failed: {e}")
        return False

def test_emergency_contacts():
    """Test emergency contacts endpoint"""
    print("\\nTesting emergency contacts...")
    try:
        response = requests.get(f"{BASE_URL}/api/emergency/contacts")
        contacts = response.json()['contacts']
        print(f"✅ Emergency contacts: {len(contacts)} contacts found")
        for contact in contacts[:2]:  # Show first 2
            print(f"   - {contact['department']}: {contact['phone_number']}")
        return True
    except Exception as e:
        print(f"❌ Emergency contacts test failed: {e}")
        return False

def test_flight_status():
    """Test flight status endpoint"""
    print("\\nTesting flight status...")
    try:
        # Test with sample flight
        response = requests.get(f"{BASE_URL}/api/flights/status", params={
            'flight_number': 'AI123',
            'departure_date': '2025-09-04'
        })
        
        if response.status_code == 200:
            flight = response.json()
            print(f"✅ Flight status: {flight['flight_number']} - {flight['status']}")
            print(f"   Route: {flight['route']}")
            print(f"   Gate: {flight['departure']['gate']}")
            return True
        else:
            print(f"❌ Flight status test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Flight status test failed: {e}")
        return False

def test_chat_functionality():
    """Test AI chatbot functionality"""
    print("\\nTesting AI chatbot...")
    try:
        # Start chat session
        session_response = requests.post(f"{BASE_URL}/api/chat/start")
        session_data = session_response.json()
        session_id = session_data['session_id']
        print(f"✅ Chat session started: {session_id[:8]}...")
        
        # Send a test message
        message_response = requests.post(f"{BASE_URL}/api/chat/message", json={
            'session_id': session_id,
            'message_text': 'Hello, where is gate A12?'
        })
        
        if message_response.status_code == 200:
            chat_data = message_response.json()
            print(f"✅ AI Response received")
            print(f"   Message: {chat_data['response'][:100]}...")
            return True
        else:
            print(f"❌ Chat message test failed: {message_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Chat functionality test failed: {e}")
        return False

def test_map_locations():
    """Test map locations endpoint"""
    print("\\nTesting map locations...")
    try:
        # Get terminals
        terminals_response = requests.get(f"{BASE_URL}/api/map/terminals")
        terminals = terminals_response.json()['terminals']
        print(f"✅ Terminals: {len(terminals)} terminals found")
        
        # Get locations
        locations_response = requests.get(f"{BASE_URL}/api/map/locations")
        locations = locations_response.json()['locations']
        print(f"✅ Locations: {len(locations)} locations found")
        
        # Test search
        search_response = requests.get(f"{BASE_URL}/api/map/search", params={'q': 'gate'})
        search_results = search_response.json()['locations']
        print(f"✅ Search results: {len(search_results)} gates found")
        
        return True
    except Exception as e:
        print(f"❌ Map locations test failed: {e}")
        return False

def test_user_registration():
    """Test user registration"""
    print("\\nTesting user registration...")
    try:
        # Generate unique username for testing
        timestamp = int(time.time())
        test_user_data = {
            'username': f'testapi{timestamp}',
            'email': f'testapi{timestamp}@example.com',
            'password': 'testpassword123',
            'full_name': 'API Test User'
        }
        
        response = requests.post(f"{BASE_URL}/api/auth/register", json=test_user_data)
        
        if response.status_code == 201:
            print(f"✅ User registration successful")
            
            # Test login with the new user
            login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
                'username_or_email': test_user_data['email'],
                'password': test_user_data['password']
            })
            
            if login_response.status_code == 200:
                login_data = login_response.json()
                print(f"✅ Login successful for new user")
                print(f"   Token received: {login_data['token'][:20]}...")
                return True
            else:
                print(f"❌ Login test failed: {login_response.status_code}")
                return False
                
        else:
            print(f"❌ User registration failed: {response.status_code}")
            print(f"   Error: {response.json()}")
            return False
            
    except Exception as e:
        print(f"❌ User registration test failed: {e}")
        return False

def test_emergency_reporting():
    """Test emergency reporting"""
    print("\\nTesting emergency reporting...")
    try:
        emergency_data = {
            'incident_type': 'General',
            'description': 'API test emergency report',
            'location': 'Terminal 1',
            'contact_phone': '+91-9999999999',
            'priority': 'Low'
        }
        
        response = requests.post(f"{BASE_URL}/api/emergency/report", json=emergency_data)
        
        if response.status_code == 201:
            print(f"✅ Emergency report successful")
            return True
        else:
            print(f"❌ Emergency report failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Emergency reporting test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("🧪 Easy Fly Backend API Tests")
    print("=" * 50)
    
    tests = [
        test_health_check,
        test_database_health,
        test_emergency_contacts,
        test_flight_status,
        test_map_locations,
        test_chat_functionality,
        test_emergency_reporting,
        test_user_registration
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test_func.__name__} failed with exception: {e}")
    
    print("\\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the server and database configuration.")
    
    return passed == total

if __name__ == '__main__':
    print("Starting API tests...")
    print("Make sure the server is running: python server.py")
    print()
    
    # Wait a moment for user to start server if needed
    input("Press Enter to start tests (make sure server is running)...")
    
    success = run_all_tests()
    
    if success:
        print("\\n🚀 Your Easy Fly backend is ready to use!")
    else:
        print("\\n🔧 Please fix the issues above before proceeding.")
    
    print("\\nPress Enter to exit...")
    input()
