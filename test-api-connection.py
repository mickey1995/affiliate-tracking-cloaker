#!/usr/bin/env python3
"""
Test script to verify WordPress API connection issues
"""

import requests
import json

def test_wordpress_api_endpoints():
    """Test common WordPress API endpoint patterns"""
    
    base_urls = [
        "http://localhost/wp-json",
        "https://localhost/wp-json", 
        "http://yoursite.com/wp-json",
        "https://yoursite.com/wp-json"
    ]
    
    endpoints = [
        "/agent6/v1/track-conversion",
        "/api/track-conversion",
        "/wp-json/agent6/v1/track-conversion"
    ]
    
    test_data = {
        "event_id": "test_event_123",
        "type": "test",
        "conversion_type": "test",
        "value": 0,
        "currency": "USD",
        "product_id": "test_product",
        "source": "test_script",
        "campaign": "api_test"
    }
    
    print("Testing WordPress API endpoints...")
    print("=" * 50)
    
    for base_url in base_urls:
        print(f"\nTesting base URL: {base_url}")
        
        for endpoint in endpoints:
            full_url = base_url + endpoint
            try:
                response = requests.post(
                    full_url,
                    json=test_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                print(f"  {endpoint}:")
                print(f"    Status: {response.status_code}")
                print(f"    Response: {response.text[:100]}...")
                
                if response.status_code == 200:
                    print(f"    ✓ SUCCESS: {full_url}")
                    return full_url
                    
            except requests.exceptions.RequestException as e:
                print(f"    ✗ ERROR: {str(e)[:50]}...")
    
    print("\n" + "=" * 50)
    print("No working endpoints found!")
    print("\nCommon issues:")
    print("1. Endpoint path mismatch - JS uses '/api/track-conversion' but WP registers '/wp-json/agent6/v1/track-conversion'")
    print("2. WordPress site URL not configured correctly")
    print("3. REST API not enabled in WordPress")
    print("4. Plugin not activated")
    print("5. Pretty permalinks not enabled")
    
    return None

def test_plugin_file():
    """Check if plugin code has issues"""
    print("\nAnalyzing plugin code...")
    
    issues = []
    
    # Check endpoint registration
    api_endpoint_found = False
    rest_api_init_found = False
    
    with open('agent6-wordpress-plugin.php', 'r') as f:
        content = f.read()
        
        if 'rest_api_init' in content:
            rest_api_init_found = True
        else:
            issues.append("Missing rest_api_init action hook")
            
        if 'register_rest_route' in content:
            api_endpoint_found = True
        else:
            issues.append("Missing register_rest_route function")
            
        if '/api/track-conversion' in content:
            issues.append("API endpoint mismatch - plugin uses '/api/track-conversion' but should use '/wp-json/agent6/v1/track-conversion'")
    
    print("Plugin analysis results:")
    if issues:
        for issue in issues:
            print(f"  ✗ {issue}")
    else:
        print("  ✓ No obvious code issues found")
    
    return issues

if __name__ == "__main__":
    test_wordpress_api_endpoints()
    test_plugin_file()