"""
Simple test script to verify login functionality
"""
import requests
import json

# Test login endpoint
url = "http://localhost:3000/api/v1/auth/login"

# Test with customer credentials
payload = {
    "username": "customer",
    "password": "customer123"
}

headers = {
    "Content-Type": "application/json"
}

print("Testing login with customer credentials...")
print(f"URL: {url}")
print(f"Payload: {payload}")

try:
    response = requests.post(url, json=payload, headers=headers)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        print("\n✅ Login successful!")
    else:
        print("\n❌ Login failed!")
        
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
