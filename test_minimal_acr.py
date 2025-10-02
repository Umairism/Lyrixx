#!/usr/bin/env python3
"""
Minimal ACRCloud test using official format
"""

import base64
import hashlib
import hmac
import time
import requests
import json

# Your credentials
ACCESS_KEY = "dXp8TOyc7ciBKu6Q"
ACCESS_SECRET = "YqxBSySUONUxwUuANQn9lGYXYGEnm88f"
HOST = "identify-us-west-2.acrcloud.com"

def test_acrcloud_minimal():
    """Test ACRCloud with minimal example."""
    
    # Generate test audio data (minimal)
    audio_data = b"test_audio_data_12345"
    
    # Generate signature
    timestamp = str(int(time.time()))
    string_to_sign = f"POST\n/v1/identify\n{ACCESS_KEY}\naudio\n1\n{timestamp}"
    
    print(f"String to sign: {repr(string_to_sign)}")
    
    signature = base64.b64encode(
        hmac.new(
            ACCESS_SECRET.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha1
        ).digest()
    ).decode('utf-8')
    
    print(f"Signature: {signature}")
    
    # Prepare request
    data = {
        'access_key': ACCESS_KEY,
        'sample_bytes': len(audio_data),
        'timestamp': timestamp,
        'signature': signature,
        'data_type': 'audio',
        'signature_version': '1'
    }
    
    files = {
        'sample': audio_data
    }
    
    url = f"https://{HOST}/v1/identify"
    print(f"URL: {url}")
    print(f"Data: {data}")
    
    try:
        response = requests.post(url, files=files, data=data, timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            status = result.get('status', {})
            print(f"ACRCloud status code: {status.get('code')}")
            print(f"ACRCloud message: {status.get('msg')}")
            
            if status.get('code') == 0:
                print("✅ API credentials are working!")
            elif status.get('code') == 1001:
                print("❌ No result found (expected with test data)")
                print("✅ But credentials are valid!")
            elif status.get('code') == 3000:
                print("❌ Invalid access key")
            elif status.get('code') == 3001:
                print("❌ Invalid access secret")
            elif status.get('code') == 3003:
                print("❌ Invalid signature")
            else:
                print(f"ℹ️ Other status: {status.get('code')} - {status.get('msg')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🧪 Minimal ACRCloud Test")
    print("=" * 30)
    test_acrcloud_minimal()
