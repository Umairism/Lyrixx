#!/usr/bin/env python3
"""
ACRCloud API Test Script

This script tests the ACRCloud API credentials and connection.
"""

import sys
import os
import requests
import base64
import hashlib
import hmac
import time
import numpy as np

# Add the src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from lyrixx.song_recognition import ACRCloudClient
from lyrixx.config_manager import get_config

def test_acrcloud_connection():
    """Test ACRCloud API connection with current credentials."""
    print("🧪 Testing ACRCloud API Connection...")
    
    try:
        # Load configuration
        config = get_config()
        
        print(f"Access Key: {config.acrcloud.access_key}")
        print(f"Access Secret: {config.acrcloud.access_secret[:8]}...")
        print(f"Host: {config.acrcloud.host}")
        
        # Create client
        client = ACRCloudClient(
            access_key=config.acrcloud.access_key,
            access_secret=config.acrcloud.access_secret,
            host=config.acrcloud.host
        )
        
        # Generate test audio (sine wave)
        print("\n🎵 Generating test audio...")
        sample_rate = 44100
        duration = 10
        frequency = 440  # A4 note
        
        t = np.linspace(0, duration, sample_rate * duration, False)
        audio_data = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        
        # Convert to int16 for ACRCloud
        audio_int16 = (audio_data * 32767).astype(np.int16)
        
        print(f"Audio samples: {len(audio_int16)}")
        print(f"Audio duration: {duration} seconds")
        
        # Test recognition
        print("\n🔍 Testing recognition...")
        result = client.recognize_audio(audio_int16, sample_rate)
        
        if result:
            print(f"✅ Recognition successful!")
            print(f"Title: {result.title}")
            print(f"Artist: {result.artist}")
        else:
            print("❌ No song recognized (expected with test audio)")
            print("✅ But API connection works!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_manual_api_call():
    """Test manual API call to verify credentials format."""
    print("\n🔧 Testing manual API call...")
    
    try:
        config = get_config()
        
        access_key = config.acrcloud.access_key
        access_secret = config.acrcloud.access_secret
        host = config.acrcloud.host
        
        # Generate test audio bytes
        test_audio = b"fake_audio_data_for_testing"
        
        # Generate signature manually
        current_time = str(int(time.time()))
        method = "POST"
        uri = "/v1/identify"
        data_type = "audio"
        signature_version = "1"
        
        string_to_sign = f"{method}\n{uri}\n{access_key}\n{data_type}\n{signature_version}\n{current_time}"
        print(f"String to sign: {string_to_sign}")
        
        signature = base64.b64encode(
            hmac.new(
                access_secret.encode('utf-8'),
                string_to_sign.encode('utf-8'),
                hashlib.sha1
            ).digest()
        ).decode('utf-8')
        
        print(f"Generated signature: {signature}")
        
        # Test endpoint
        endpoint = f"https://{host}/v1/identify"
        print(f"Endpoint: {endpoint}")
        
        # Test data
        data = {
            'access_key': access_key,
            'sample_bytes': len(test_audio),
            'timestamp': current_time,
            'signature': signature,
            'data_type': 'audio',
            'signature_version': '1'
        }
        
        files = {
            'sample': ('test.wav', test_audio, 'audio/wav')
        }
        
        print("\n📡 Making test request...")
        response = requests.post(endpoint, files=files, data=data, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            status = result.get('status', {})
            print(f"ACRCloud Status Code: {status.get('code')}")
            print(f"ACRCloud Message: {status.get('msg')}")
        
    except Exception as e:
        print(f"❌ Manual test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🎵 Lyrixx ACRCloud API Test")
    print("=" * 40)
    
    test_acrcloud_connection()
    test_manual_api_call()
    
    print("\n" + "=" * 40)
    print("Test completed!")
