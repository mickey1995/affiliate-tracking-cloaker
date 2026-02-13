#!/usr/bin/env python3
"""
Alternative WordPress Authentication Method
Use WordPress POST login session + REST API
"""

import requests
import base64
from urllib.parse import urljoin

class WordPressAuthSession:
    def __init__(self, site_url, username, password):
        self.site_url = site_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        
    def login_via_form(self):
        """Login via WordPress admin form and get session cookies"""
        login_url = f"{self.site_url}/wp-login.php"
        
        # Get login page to get nonce
        response = self.session.get(login_url)
        if response.status_code != 200:
            print(f"Failed to get login page: {response.status_code}")
            return False
            
        # Extract form data (simplified)
        login_data = {
            'log': self.username,
            'pwd': self.password,
            'rememberme': 'forever',
            'wp-submit': 'Log In',
            'redirect_to': f"{self.site_url}/wp-admin/",
            'testcookie': '1'
        }
        
        # Submit login form
        response = self.session.post(login_url, data=login_data)
        
        # Check if login successful (redirected to admin)
        if response.status_code == 302 or 'wp-admin' in response.url:
            print("Form login successful!")
            return True
        else:
            print("Form login failed")
            return False
    
    def test_api_access(self):
        """Test REST API with session cookies"""
        headers = {
            'Content-Type': 'application/json',
            'X-WP-Nonce': self.get_nonce()
        }
        
        try:
            response = self.session.get(f"{self.site_url}/wp-json/wp/v2/users/me", headers=headers)
            print(f"API Access Status: {response.status_code}")
            
            if response.status_code == 200:
                user_data = response.json()
                print(f"User: {user_data.get('name', 'Unknown')}")
                return True
            else:
                print(f"API Response: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"API Access Error: {str(e)}")
            return False
    
    def get_nonce(self):
        """Get WordPress nonce for API requests"""
        try:
            response = self.session.get(f"{self.site_url}/wp-json/wp/v2/")
            if response.status_code == 200:
                # Try to extract nonce from headers
                return response.headers.get('X-WP-Nonce', '')
            return ''
        except:
            return ''

def test_alternative_auth():
    print("Testing Alternative WordPress Authentication Method")
    print("=" * 55)
    
    # Try form-based authentication
    auth = WordPressAuthSession(
        site_url="https://aiflow.to",
        username="auto poster",
        password="onCjjTSPO2z5DEw8ESY6IF1y"
    )
    
    # Step 1: Try form login
    if auth.login_via_form():
        print("✅ Form authentication successful")
        
        # Step 2: Test API access
        if auth.test_api_access():
            print("✅ Full authentication working!")
            return True
        else:
            print("❌ API access failed")
    else:
        print("❌ Form authentication failed")
    
    return False

if __name__ == "__main__":
    success = test_alternative_auth()
    
    if success:
        print("\n🎉 Alternative authentication method works!")
        print("Update auto-poster to use session-based authentication")
    else:
        print("\n❌ All authentication methods failed")
        print("WordPress configuration or security may be blocking API access")