#!/usr/bin/env python3
"""
Debug ACRCloud authentication - test the exact API call
"""

import requests
import hashlib
import hmac
import base64
import time
import json

# Your credentials from config
access_key = "Vrrzm46Ph70lqDWX"
access_secret = "He4pSrROoUv6cLgi2l7spAU1HpwAoSZK"
host = "identify-us-west-2.acrcloud.com"

def generate_signature(method, uri, access_key, data_type, signature_version, timestamp, access_secret):
    """Generate signature for ACRCloud API request."""
    string_to_sign = f"{method}\n{uri}\n{access_key}\n{data_type}\n{signature_version}\n{timestamp}"
    print(f"String to sign: {repr(string_to_sign)}")
    
    signature = base64.b64encode(
        hmac.new(
            access_secret.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha1
        ).digest()
    ).decode('utf-8')
    
    print(f"Generated signature: {signature}")
    return signature

def test_acrcloud_auth():
    """Test ACRCloud authentication with current credentials"""
    
    print(f"Testing ACRCloud authentication...")
    print(f"Access Key: {access_key}")
    print(f"Access Secret: {access_secret[:10]}...") 
    print(f"Host: {host}")
    
    # Create test audio data
    test_audio = b"dummy_audio_for_testing_authentication_only"
    
    # Prepare request parameters
    current_time = str(int(time.time()))
    endpoint = f"https://{host}/v1/identify"
    
    signature = generate_signature(
        method="POST",
        uri="/v1/identify",
        access_key=access_key,
        data_type="audio",
        signature_version="1",
        timestamp=current_time,
        access_secret=access_secret
    )
    
    # Request data
    data = {
        'access_key': access_key,
        'sample_bytes': len(test_audio),
        'timestamp': current_time,
        'signature': signature,
        'data_type': 'audio',
        'signature_version': '1'
    }
    
    # Files data
    files = {
        'sample': ('audio.wav', test_audio, 'audio/wav')
    }
    
    print(f"\nRequest data:")
    for key, value in data.items():
        if key == 'signature':
            print(f"  {key}: {value[:20]}...")
        else:
            print(f"  {key}: {value}")
    
    print(f"\nMaking request to: {endpoint}")
    
    try:
        # Make request
        response = requests.post(
            endpoint,
            files=files,
            data=data,
            timeout=30
        )
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        try:
            response_json = response.json()
            print(f"Response JSON: {json.dumps(response_json, indent=2)}")
            
            # Check for specific error codes
            status = response_json.get('status', {})
            error_code = status.get('code')
            error_msg = status.get('msg', 'Unknown error')
            
            if error_code:
                print(f"\nError Analysis:")
                print(f"  Code: {error_code}")
                print(f"  Message: {error_msg}")
                
                if error_code == 3000:
                    print("  -> Invalid access key")
                elif error_code == 3001:
                    print("  -> Invalid access secret")
                elif error_code == 3003:
                    print("  -> Invalid signature")
                elif error_code == 3004:
                    print("  -> Account inactive/expired")
                elif error_code == 1001:
                    print("  -> No music found (this is OK for dummy data)")
                
        except ValueError:
            print(f"Response Text: {response.text}")
            
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_acrcloud_auth()
