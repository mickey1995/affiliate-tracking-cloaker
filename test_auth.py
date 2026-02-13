#!/usr/bin/env python3
"""
Test WordPress authentication for aiflow.to
"""

import requests
import base64

def test_auth():
    # Test different username formats
    usernames = [
        "auto poster",
        "auto%20poster", 
        "autoposter",
        "auto_poster"
    ]
    
    password = "3oCaL2LJTuzVCAvirw6Jqbbj"
    site_url = "https://aiflow.to"
    
    for username in usernames:
        print(f"\nTesting username: '{username}'")
        
        # Create authentication header
        credentials = f"{username}:{password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json',
            'User-Agent': 'WordPress-Test/1.0'
        }
        
        try:
            response = requests.get(f"{site_url}/wp-json/wp/v2/users/me", headers=headers)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
            if response.status_code == 200:
                print("✅ SUCCESS! Authentication worked!")
                user_data = response.json()
                print(f"Connected as: {user_data.get('name', 'Unknown')}")
                return username, password
                
        except Exception as e:
            print(f"Error: {str(e)}")
    
    print("\n❌ No username format worked")
    return None, None

if __name__ == "__main__":
    username, password = test_auth()
    
    if username:
        print(f"\n✅ Working username: '{username}'")
        print("Update config.py with this username format")
    else:
        print("\n❌ All authentication attempts failed")
        print("Please check:")
        print("1. Application password is correct")
        print("2. User has proper permissions in WordPress")
        print("3. REST API is enabled on the site")