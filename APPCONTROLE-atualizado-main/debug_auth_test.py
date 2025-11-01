#!/usr/bin/env python3
"""
Debug authentication issues
"""

import requests
import os

BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://budget-master-299.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

def test_no_auth():
    """Test endpoint without any authorization header"""
    print("Testing /auth/me without any authorization header...")
    
    response = requests.get(f"{API_BASE}/auth/me")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    print(f"Headers: {response.headers}")
    
def test_invalid_auth():
    """Test endpoint with invalid authorization header"""
    print("\nTesting /auth/me with invalid token...")
    
    headers = {'Authorization': 'Bearer invalid_token_123'}
    response = requests.get(f"{API_BASE}/auth/me", headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

def test_malformed_auth():
    """Test endpoint with malformed authorization header"""
    print("\nTesting /auth/me with malformed auth header...")
    
    headers = {'Authorization': 'invalid_format'}
    response = requests.get(f"{API_BASE}/auth/me", headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

if __name__ == "__main__":
    test_no_auth()
    test_invalid_auth()
    test_malformed_auth()