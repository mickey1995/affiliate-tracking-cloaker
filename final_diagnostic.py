#!/usr/bin/env python3
"""
Final WordPress Authentication Diagnostic
"""

import requests
import base64

def final_diagnostic():
    print("WordPress Final Diagnostic for aiflow.to")
    print("=" * 50)
    
    # Test 1: Basic API access
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/")
        print(f"1. API Accessibility: {response.status_code}")
        if response.status_code != 200:
            print("   WordPress REST API not accessible")
            return
        else:
            print("   WordPress REST API is accessible")
    except Exception as e:
        print(f"   Error accessing API: {str(e)}")
        return
    
    # Test 2: Check authentication methods available
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/users/me")
        print(f"2. Unauthenticated User Access: {response.status_code}")
        if response.status_code == 401:
            print("   Authentication required (expected)")
        else:
            print(f"   Unexpected response: {response.text[:100]}")
    except Exception as e:
        print(f"   Error: {str(e)}")
    
    # Test 3: Try provided credentials
    print("\n3. Testing Provided Credentials:")
    
    # The credentials might be in different format
    username = "tryn password"
    password = "i forgotmtomnupdater it"
    
    print(f"   Username: '{username}'")
    print(f"   Password length: {len(password)} characters")
    
    # Try different base64 encodings
    credentials_variants = [
        f"{username}:{password}",
        f"tryn password:i forgotmtomnupdater it",
        "trynpassword:i forgotmtomnupdater it",
    ]
    
    for i, creds in enumerate(credentials_variants, 1):
        print(f"   Attempt {i}:")
        encoded_credentials = base64.b64encode(creds.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.get("https://aiflow.to/wp-json/wp/v2/users/me", headers=headers)
            print(f"     Status: {response.status_code}")
            
            if response.status_code == 200:
                print("     SUCCESS: Authentication working!")
                user_data = response.json()
                print(f"     User: {user_data.get('name', 'Unknown')}")
                return True
            else:
                print(f"     Failed: {response.text[:100]}")
        except Exception as e:
            print(f"     Error: {str(e)}")
    
    print("\n4. RECOMMENDATIONS:")
    print("   a) Verify application password was created correctly")
    print("   b) Ensure user has 'Author' or higher role")
    print("   c) Try with main admin account credentials")
    print("   d) Check for security plugins blocking REST API")
    print("   e) Verify .htaccess allows REST API access")
    
    return False

if __name__ == "__main__":
    success = final_diagnostic()
    
    if not success:
        print("\n" + "=" * 50)
        print("NEXT STEPS:")
        print("1. Go to WordPress admin: https://aiflow.to/wp-admin")
        print("2. Users > Your Profile > Application Passwords")
        print("3. Create NEW application password")
        print("4. Copy EXACT password shown")
        print("5. Provide exact credentials here")
        print("   (WordPress shows format: username password)")
        print("=" * 50)