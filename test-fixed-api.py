import requests
import json

def test_fixed_endpoint():
    """Test the corrected WordPress API endpoint"""
    
    # Test URLs - replace with your actual WordPress site URL
    test_urls = [
        "http://localhost/wp-json/agent6/v1/track-conversion",
        "https://localhost/wp-json/agent6/v1/track-conversion"
    ]
    
    test_data = {
        "event_id": "test_connection_123",
        "type": "connection_test",
        "conversion_type": "test",
        "value": 0,
        "currency": "USD",
        "product_id": "test_product",
        "source": "api_test_script",
        "campaign": "connection_test"
    }
    
    print("Testing corrected WordPress API endpoint...")
    print("=" * 50)
    
    for url in test_urls:
        print(f"\nTesting: {url}")
        
        try:
            response = requests.post(
                url,
                json=test_data,
                headers={
                    'Content-Type': 'application/json',
                    'User-Agent': 'AIFlow-API-Test/1.0'
                },
                timeout=10,
                verify=False
            )
            
            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            try:
                response_json = response.json()
                print(f"Response Body: {json.dumps(response_json, indent=2)}")
                
                if response.status_code == 200 and response_json.get('success'):
                    print("✓ SUCCESS: API connection working!")
                    return True
                else:
                    print("✗ API returned error or non-success response")
                    
            except json.JSONDecodeError:
                print(f"Raw Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("✗ Connection refused - WordPress server not running")
        except requests.exceptions.Timeout:
            print("✗ Request timeout")
        except Exception as e:
            print(f"✗ Unexpected error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("Connection test complete.")
    print("\nNext steps:")
    print("1. Ensure WordPress is running on localhost")
    print("2. Make sure the plugin is activated")
    print("3. Check that REST API is enabled in WordPress settings")
    print("4. Verify pretty permalinks are enabled")
    
    return False

if __name__ == "__main__":
    test_fixed_endpoint()