#!/usr/bin/env python3
"""
Debug WordPress authentication for aiflow.to
"""

import requests
import base64
import json

def debug_auth():
    print("WordPress Authentication Debug for aiflow.to")
    print("=" * 50)
    
    # Test API endpoint first
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/")
        print(f"API Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ WordPress REST API is accessible")
        else:
            print("❌ WordPress REST API not accessible")
            return
    except Exception as e:
        print(f"❌ Error accessing API: {str(e)}")
        return
    
    # Test authentication with provided credentials
    username = "auto poster"
    password = "3oCaL2LJTuzVCAvirw6Jqbbj"
    
    # WordPress application passwords use the space in username
    credentials = f"{username}:{password}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded_credentials}',
        'Content-Type': 'application/json'
    }
    
    print(f"\nTesting authentication...")
    print(f"Username: '{username}'")
    print(f"Password length: {len(password)} characters")
    
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/users/me", headers=headers)
        print(f"Auth Response Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Authentication successful!")
            user_data = response.json()
            print(f"User: {user_data.get('name', 'Unknown')}")
            print(f"Email: {user_data.get('email', 'N/A')}")
            print(f"Roles: {user_data.get('roles', [])}")
            
            # Test creating a post
            test_post_data = {
                'title': 'Auto-Posting Test Connection',
                'content': 'This is a test post to verify the auto-posting system is working.',
                'status': 'draft'
            }
            
            post_response = requests.post(
                "https://aiflow.to/wp-json/wp/v2/posts", 
                headers=headers, 
                json=test_post_data
            )
            
            print(f"Post Creation Status: {post_response.status_code}")
            if post_response.status_code == 201:
                print("✅ Post creation successful!")
                post_data = post_response.json()
                print(f"Post ID: {post_data['id']}")
                return True
            else:
                print(f"Post creation failed: {post_response.text}")
                return False
                
        else:
            print(f"❌ Authentication failed")
            print(f"Response: {response.text}")
            
            # Check if application passwords are properly configured
            print("\nTroubleshooting tips:")
            print("1. Verify application password was created correctly")
            print("2. Check user has 'author' or higher role")
            print("3. Ensure REST API is enabled")
            print("4. Try regenerating the application password")
            
    except Exception as e:
        print(f"❌ Error during authentication: {str(e)}")
    
    return False

if __name__ == "__main__":
    success = debug_auth()
    if success:
        print("\n✅ Auto-posting system is ready to use!")
    else:
        print("\n❌ Authentication needs to be resolved")