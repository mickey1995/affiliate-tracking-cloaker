#!/usr/bin/env python3
"""
Complete WordPress Configuration Diagnostic
"""

import requests
import base64

def comprehensive_diagnostic():
    print("WordPress Configuration Diagnostic for aiflow.to")
    print("=" * 55)
    
    # Test 1: Basic WordPress accessibility
    print("1. Testing WordPress Site Accessibility")
    try:
        response = requests.get("https://aiflow.to")
        print(f"   Main Site: {response.status_code}")
    except Exception as e:
        print(f"   Error: {str(e)}")
        return
    
    try:
        response = requests.get("https://aiflow.to/wp-admin/")
        print(f"   Admin Panel: {response.status_code}")
    except Exception as e:
        print(f"   Admin Error: {str(e)}")
    
    # Test 2: REST API endpoints
    print("\n2. Testing REST API Endpoints")
    endpoints = [
        "/wp-json/",
        "/wp-json/wp/v2/",
        "/wp-json/wp/v2/users",
        "/wp-json/wp/v2/posts"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"https://aiflow.to{endpoint}")
            print(f"   {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"   {endpoint}: Error - {str(e)}")
    
    # Test 3: Authentication methods
    print("\n3. Testing Authentication Methods")
    
    # Method A: Application Password
    print("   Method A: Application Password")
    username = "auto poster"
    password = "onCjjTSPO2z5DEw8ESY6IF1y"
    
    try:
        credentials = f"{username}:{password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
        
        response = requests.get("https://aiflow.to/wp-json/wp/v2/users/me", headers=headers)
        print(f"      Status: {response.status_code}")
        
        if response.status_code == 200:
            print("      SUCCESS: Application Password working!")
            return True
        else:
            print("      FAILED: Application Password not working")
    except Exception as e:
        print(f"      Error: {str(e)}")
    
    # Test 4: Check for common WordPress issues
    print("\n4. Checking Common WordPress Issues")
    
    # Check for required headers
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/")
        print(f"   API Response Headers:")
        print(f"      Content-Type: {response.headers.get('Content-Type', 'Not set')}")
        print(f"      X-WP-Total: {response.headers.get('X-WP-Total', 'Not set')}")
        print(f"      Link: {response.headers.get('Link', 'Not set')}")
    except Exception as e:
        print(f"   Header Error: {str(e)}")
    
    # Test 5: WordPress version and capabilities
    print("\n5. WordPress Configuration Check")
    try:
        response = requests.get("https://aiflow.to/wp-json/wp/v2/")
        if response.status_code == 200:
            data = response.json()
            print("   REST API Configuration:")
            for route in data.get('routes', {}).keys():
                if 'users' in route or 'posts' in route:
                    print(f"      Available: {route}")
        else:
            print("   REST API not accessible")
    except Exception as e:
        print(f"   Config Error: {str(e)}")
    
    print("\n6. RECOMMENDATIONS")
    print("   a) Verify WordPress version is 5.6+")
    print("   b) Check REST API is enabled in wp-config.php")
    print("   c) Ensure no security plugins blocking API")
    print("   d) Verify user has 'author' role or higher")
    print("   e) Try different WordPress user account")
    print("   f) Check .htaccess for REST API restrictions")
    
    return False

if __name__ == "__main__":
    success = comprehensive_diagnostic()
    
    if not success:
        print("\n" + "=" * 55)
        print("NEXT STEPS:")
        print("1. Contact WordPress hosting support")
        print("2. Verify REST API is enabled: add to wp-config.php")
        print("   define('WP_REST_SERVER', true);")
        print("3. Install JWT Authentication plugin")
        print("4. Check for conflicting security plugins")
        print("=" * 55)