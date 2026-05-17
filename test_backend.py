#!/usr/bin/env python3
"""
Simple Backend Test - Demonstrates API functionality
"""

import requests
import json
import time

def test_backend_apis():
    """Test the backend APIs"""
    base_url = "http://127.0.0.1:5000"
    
    print("🧪 Testing Enhanced Airport Management System Backend")
    print("=" * 60)
    
    # Test endpoints
    endpoints = [
        {"path": "/api/flights", "description": "Flight Status API"},
        {"path": "/api/emergency-contacts", "description": "Emergency Contacts API"},
        {"path": "/api/chat/sessions", "description": "AI Chat Sessions API"},
        {"path": "/api/locations", "description": "Map Locations API"}
    ]
    
    for endpoint in endpoints:
        try:
            print(f"\n🔍 Testing {endpoint['description']}")
            print(f"   URL: {base_url}{endpoint['path']}")
            
            response = requests.get(f"{base_url}{endpoint['path']}", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success: {len(data)} records found")
                
                # Show sample data for flights
                if endpoint['path'] == '/api/flights' and len(data) > 0:
                    sample = data[0]
                    print(f"   📊 Sample Flight: {sample.get('flight_number', 'N/A')} - {sample.get('status', 'N/A')}")
                    
            elif response.status_code == 404:
                print(f"   ⚠️  Endpoint not implemented (404) - This is expected for demo")
            else:
                print(f"   ❌ Error: Status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Connection Error: {e}")
    
    print(f"\n🌐 Frontend Pages:")
    print(f"   • Login Page: file:///{__file__.replace('test_backend.py', 'login.html')}")
    print(f"   • Dashboard: file:///{__file__.replace('test_backend.py', 'dashboard.html')}")  
    print(f"   • Interactive Map: file:///{__file__.replace('test_backend.py', 'interactive_map.html')}")
    print(f"   • Offers Page: file:///{__file__.replace('test_backend.py', 'offers.html')}")
    
def main():
    """Main test function"""
    try:
        test_backend_apis()
        print("\n🎉 Backend test completed!")
        print("\n📝 Next Steps:")
        print("   1. Open login.html in your browser")
        print("   2. Login with any credentials (demo@example.com / password)")
        print("   3. Navigate to Interactive Map to test enhanced features")
        print("   4. Try the Offers page with cross-navigation")
        print("   5. Test the smart search and turn-by-turn directions")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    main()
