"""
Simple test script for Easy Fly Demo API
Tests key endpoints while server is running
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_api_endpoint(name, method, url, data=None, params=None):
    """Test a single API endpoint"""
    print(f"\n🧪 Testing {name}...")
    print(f"   {method} {url}")
    
    try:
        if method == 'GET':
            response = requests.get(url, params=params)
        elif method == 'POST':
            response = requests.post(url, json=data)
        else:
            print(f"   ❌ Unsupported method: {method}")
            return False
        
        if response.status_code >= 200 and response.status_code < 300:
            print(f"   ✅ Status: {response.status_code}")
            result = response.json()
            
            # Pretty print first few keys/values
            if isinstance(result, dict):
                for key, value in list(result.items())[:3]:
                    if isinstance(value, (str, int, bool)):
                        print(f"   📄 {key}: {value}")
                    elif isinstance(value, list) and len(value) > 0:
                        print(f"   📄 {key}: {len(value)} items")
                    elif isinstance(value, dict):
                        print(f"   📄 {key}: {{...}} (dict with {len(value)} keys)")
            
            return True
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   📄 Error: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Connection Error: Server not running or unreachable")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def run_demo_tests():
    """Run demonstration tests"""
    print("🛫 Easy Fly API Demo Tests")
    print("=" * 50)
    
    # Test 1: Health Check
    test_api_endpoint("Health Check", "GET", f"{BASE_URL}/")
    
    # Test 2: Database Health
    test_api_endpoint("Database Health", "GET", f"{BASE_URL}/api/health/database")
    
    # Test 3: Emergency Contacts
    test_api_endpoint("Emergency Contacts", "GET", f"{BASE_URL}/api/emergency/contacts")
    
    # Test 4: Flight Status
    test_api_endpoint("Flight Status (AI123)", "GET", f"{BASE_URL}/api/flights/status", 
                     params={"flight_number": "AI123"})
    
    # Test 5: Flight Departures
    test_api_endpoint("Flight Departures", "GET", f"{BASE_URL}/api/flights/departures")
    
    # Test 6: User Registration
    test_user_data = {
        "username": f"demouser{int(time.time())}",
        "email": f"demo{int(time.time())}@example.com",
        "password": "demopassword123",
        "full_name": "Demo User"
    }
    
    reg_result = test_api_endpoint("User Registration", "POST", f"{BASE_URL}/api/auth/register", 
                                  data=test_user_data)
    
    # Test 7: User Login
    if reg_result:
        login_data = {
            "username_or_email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        test_api_endpoint("User Login", "POST", f"{BASE_URL}/api/auth/login", data=login_data)
    
    # Test 8: Chat Session
    test_api_endpoint("Chat Session Start", "POST", f"{BASE_URL}/api/chat/start")
    
    print("\n" + "=" * 50)
    print("✅ Demo tests completed!")
    print("🌐 You can also test in browser: http://localhost:5000/")
    print("📱 Or test the login page: login_backend.html")

if __name__ == '__main__':
    print("Make sure the demo server is running (python demo_server.py)")
    print("Press Enter to start tests...")
    input()
    
    run_demo_tests()
    
    print("\nPress Enter to exit...")
    input()
