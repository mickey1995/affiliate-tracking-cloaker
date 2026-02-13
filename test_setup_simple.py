#!/usr/bin/env python3
"""
Quick test script for WordPress Auto-Poster
"""

import sys
import json
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    try:
        import requests
        import base64
        from datetime import datetime, timedelta
        from dataclasses import dataclass
        print("[OK] All required Python modules available")
        return True
    except ImportError as e:
        print(f"[ERROR] Missing required module: {e}")
        return False

def test_config():
    """Test if config.py exists and is properly formatted"""
    config_file = Path("config.py")
    config_example = Path("config_example.py")
    
    if not config_file.exists():
        print("[WARNING] config.py not found. Copying from config_example.py")
        if config_example.exists():
            with open(config_example, 'r') as src, open(config_file, 'w') as dst:
                dst.write(src.read())
            print("[OK] config.py created from template")
            print("[INFO] Please edit config.py with your actual WordPress credentials")
        else:
            print("[ERROR] config_example.py not found")
            return False
    else:
        print("[OK] config.py exists")
    
    try:
        from config import WORDPRESS_CONFIG
        required_keys = ['site_url', 'username', 'application_password']
        
        for key in required_keys:
            if key not in WORDPRESS_CONFIG:
                print(f"[ERROR] Missing required config key: {key}")
                return False
            elif WORDPRESS_CONFIG[key] in [f'your_{key}', '']:
                print(f"[WARNING] {key} not configured")
        
        print("[OK] Configuration file properly formatted")
        return True
    except Exception as e:
        print(f"[ERROR] Error importing config: {e}")
        return False

def test_sample_data():
    """Test if sample posts data is valid"""
    sample_file = Path("sample_posts.json")
    
    if not sample_file.exists():
        print("[WARNING] sample_posts.json not found")
        return True  # Not critical
    
    try:
        with open(sample_file, 'r') as f:
            posts = json.load(f)
        
        if not isinstance(posts, list):
            print("[ERROR] sample_posts.json should contain a list of posts")
            return False
        
        required_fields = ['title', 'content']
        for i, post in enumerate(posts):
            for field in required_fields:
                if field not in post:
                    print(f"[ERROR] Post {i+1} missing required field: {field}")
                    return False
        
        print(f"[OK] sample_posts.json contains {len(posts)} valid posts")
        return True
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in sample_posts.json: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Error reading sample_posts.json: {e}")
        return False

def test_wordpress_connection():
    """Test connection to WordPress site (without authentication)"""
    try:
        import requests
        from config import WORDPRESS_CONFIG
        
        site_url = WORDPRESS_CONFIG['site_url']
        api_url = f"{site_url.rstrip('/')}/wp-json"
        
        response = requests.get(api_url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] WordPress REST API accessible at {site_url}")
            print(f"      Site name: {data.get('name', 'Unknown')}")
            
            # Check if required namespaces are available
            namespaces = data.get('namespaces', [])
            if 'wp/v2' in namespaces:
                print("[OK] WordPress REST API v2 available")
            else:
                print("[ERROR] WordPress REST API v2 not available")
                return False
            
            return True
        else:
            print(f"[ERROR] WordPress API not accessible: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Error connecting to WordPress: {e}")
        return False

def main():
    """Run all tests"""
    print("Testing WordPress Auto-Poster Setup\n")
    
    tests = [
        ("Python Dependencies", test_imports),
        ("Configuration File", test_config),
        ("Sample Data", test_sample_data),
        ("WordPress Connection", test_wordpress_connection)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"[TEST] {test_name}:")
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"[ERROR] Test failed with error: {e}")
            results.append(False)
    
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(results)
    total = len(results)
    
    for i, (test_name, _) in enumerate(tests):
        status = "[PASS]" if results[i] else "[FAIL]"
        print(f"{test_name:<25} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nAll tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Edit config.py with your WordPress credentials")
        print("2. Test authentication: python wp_cli.py test")
        print("3. Create your first post: python wp_cli.py create 'Test Post' --content 'Hello World'")
    else:
        print("\nSome tests failed. Please resolve the issues above.")
        print("\nFor detailed setup instructions, run: python setup_guide.py")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)