import requests
import json

def test_production_endpoint():
    """Test the production WordPress API endpoint"""
    
    # Production endpoint
    url = "https://aiflow.to/wp-json/agent6/v1/track-conversion"
    
    test_data = {
        "event_id": "test_connection_456",
        "type": "connection_test",
        "conversion_type": "test",
        "value": 0,
        "currency": "USD",
        "product_id": "test_product",
        "source": "api_test_script",
        "campaign": "production_test"
    }
    
    print("Testing production WordPress API endpoint...")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"Data: {json.dumps(test_data, indent=2)}")
    
    try:
        response = requests.post(
            url,
            json=test_data,
            headers={
                'Content-Type': 'application/json',
                'User-Agent': 'AIFlow-API-Test/1.0'
            },
            timeout=15
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_json = response.json()
            print(f"Response Body: {json.dumps(response_json, indent=2)}")
            
            if response.status_code == 200 and response_json.get('success'):
                print("\n✓ SUCCESS: API connection working!")
                print("The tracking script should now be able to send data to aiflow.to")
                return True
            elif response.status_code == 404:
                print("\n✗ ERROR: Endpoint not found (404)")
                print("Possible causes:")
                print("- Plugin not activated on aiflow.to")
                print("- WordPress REST API disabled")
                print("- Permalinks not configured properly")
            elif response.status_code == 500:
                print("\n✗ ERROR: Server error (500)")
                print("Check WordPress error logs on aiflow.to")
            else:
                print(f"\n✗ ERROR: Unexpected status code {response.status_code}")
                
        except json.JSONDecodeError:
            print(f"Raw Response: {response.text}")
            print("Response is not valid JSON")
            
    except requests.exceptions.ConnectionError as e:
        print(f"\n✗ Connection Error: {str(e)}")
        print("Cannot reach aiflow.to - check DNS and network connectivity")
    except requests.exceptions.Timeout:
        print("\n✗ Request timeout")
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Connection test complete.")
    
    return False

if __name__ == "__main__":
    test_production_endpoint()