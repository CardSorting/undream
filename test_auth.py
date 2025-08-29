"""
Test script for the new authentication system
"""

import requests
import json
import sys

# Configuration
BASE_URL = "http://localhost:5000"
TEST_EMAIL = "test@example.com"
TEST_USERNAME = "testuser"
TEST_PASSWORD = "testpassword123"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✓ Health endpoint working")
        return True
    else:
        print(f"✗ Health endpoint failed: {response.status_code}")
        return False

def test_register():
    """Test user registration"""
    print("Testing user registration...")
    data = {
        "username": TEST_USERNAME,
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    response = requests.post(f"{BASE_URL}/auth/register", json=data)
    if response.status_code == 201:
        print("✓ User registration successful")
        return True
    elif response.status_code == 400 and "already registered" in response.text:
        print("✓ User already exists (expected)")
        return True
    else:
        print(f"✗ User registration failed: {response.status_code} - {response.text}")
        return False

def test_login():
    """Test user login"""
    print("Testing user login...")
    data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=data)
    if response.status_code == 200:
        print("✓ User login successful")
        return response.cookies
    else:
        print(f"✗ User login failed: {response.status_code} - {response.text}")
        return None

def test_protected_endpoint(cookies):
    """Test accessing a protected endpoint"""
    print("Testing protected endpoint...")
    response = requests.get(f"{BASE_URL}/api/credits", cookies=cookies)
    if response.status_code == 200:
        print("✓ Protected endpoint accessible")
        return True
    else:
        print(f"✗ Protected endpoint failed: {response.status_code} - {response.text}")
        return False

def test_profile(cookies):
    """Test user profile endpoint"""
    print("Testing user profile...")
    response = requests.get(f"{BASE_URL}/auth/profile", cookies=cookies)
    if response.status_code == 200:
        profile = response.json()
        print(f"✓ User profile retrieved: {profile.get('username')}")
        return True
    else:
        print(f"✗ User profile failed: {response.status_code} - {response.text}")
        return False

def test_logout(cookies):
    """Test user logout"""
    print("Testing user logout...")
    response = requests.post(f"{BASE_URL}/auth/logout", cookies=cookies)
    if response.status_code == 200:
        print("✓ User logout successful")
        return True
    else:
        print(f"✗ User logout failed: {response.status_code} - {response.text}")
        return False

def test_api_key_auth():
    """Test API key authentication (backward compatibility)"""
    print("Testing API key authentication...")
    headers = {
        "X-API-Key": "default-key"
    }
    response = requests.get(f"{BASE_URL}/api/product-types", headers=headers)
    if response.status_code == 200:
        print("✓ API key authentication working")
        return True
    else:
        print(f"✗ API key authentication failed: {response.status_code} - {response.text}")
        return False

def main():
    """Run all tests"""
    print("Starting authentication system tests...")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 6
    
    # Test health endpoint
    if test_health():
        tests_passed += 1
    
    # Test user registration
    if test_register():
        tests_passed += 1
    
    # Test user login
    cookies = test_login()
    if cookies:
        tests_passed += 1
        
        # Test protected endpoint
        if test_protected_endpoint(cookies):
            tests_passed += 1
        
        # Test user profile
        if test_profile(cookies):
            tests_passed += 1
        
        # Test user logout
        if test_logout(cookies):
            tests_passed += 1
    
    # Test API key authentication
    if test_api_key_auth():
        tests_passed += 1
    
    print("=" * 50)
    print(f"Tests completed: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Authentication system is working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
