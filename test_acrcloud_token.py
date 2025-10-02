#!/usr/bin/env python3
"""
Quick test script to verify ACRCloud Personal Access Token
"""

import requests
import json

# Your Personal Access Token
token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiI3IiwianRpIjoiZWVkZGRlYzQzMTk5MTk1YjExZThhNGZjZDA1M2ExMTc4MzUyZmNmNDUwYzg5ODMwODg3NTI4Njg5MmJhZjc5MTNjMmI2OThiNWRkOWJiNTIiLCJpYXQiOjE3NTg1MTQxNjMuNzEzOTIxLCJuYmYiOjE3NTg1MTQxNjMuNzEzOTI1LCJleHAiOjIwNzQwNDY5NjEuNjg0NjM5LCJzdWIiOiIyNzEwMzMiLCJzY29wZXMiOlsiKiIsIndyaXRlLWFsbCIsInJlYWQtYWxsIiwiYnVja2V0cyIsIndyaXRlLWJ1Y2tldHMiLCJyZWFkLWJ1Y2tldHMiLCJhdWRpb3MiLCJ3cml0ZS1hdWRpb3MiLCJyZWFkLWF1ZGlvcyIsImNoYW5uZWxzIiwid3JpdGUtY2hhbm5lbHMiLCJyZWFkLWNoYW5uZWxzIiwiYmFzZS1wcm9qZWN0cyIsIndyaXRlLWJhc2UtcHJvamVjdHMiLCJyZWFkLWJhc2UtcHJvamVjdHMiLCJ1Y2YiLCJ3cml0ZS11Y2YiLCJyZWFkLXVjZiIsImRlbGV0ZS11Y2YiLCJibS1wcm9qZWN0cyIsImJtLWNzLXByb2plY3RzIiwid3JpdGUtYm0tY3MtcHJvamVjdHMiLCJyZWFkLWJtLWNzLXByb2plY3RzIiwiYm0tYmQtcHJvamVjdHMiLCJ3cml0ZS1ibS1iZC1wcm9qZWN0cyIsInJlYWQtYm0tYmQtcHJvamVjdHMiLCJmaWxlc2Nhbm5pbmciLCJ3cml0ZS1maWxlc2Nhbm5pbmciLCJyZWFkLWZpbGVzY2FubmluZyIsIm1ldGFkYXRhIiwicmVhZC1tZXRhZGF0YSJdfQ.ZjdH0O9bIpsfxD-b79ipbup6XkzreZNVqf4riZfRshZuNlNa0wy9PxuJnQKxaecR-eLGs5pVUWCCiaIadg3Bm6L0F_IFzy2AbII4olW0-eCsI7vdIi_FZsYcWPIqJF03lPhXGt04ruflIaKKNqhYhbbqAgmzhe-mUMQOMb9jnHwYzxsN4_Zfv97rZEiyCKByx513VOkBiZc-FgxbYK_bUZ7_2veR3vZbKDZwn58QHZ1MneIHqK39pz4sSRXjevgA6GeA1phGqapBhqkxhVIs-Iu379IQQkW-3UELf4N2054uAsP65W-IOl7qs41uNaTMo_8zSS_-Y2A88OqTOj1esB5PRc1DkA1nDeoTweZ4j6BRzc0RbumcRbQnfFN4Gjy1HXc3r0xWrvSTtV7mq24fWXiwW3plsSM3A9twSeboNwSn4NBsP7mwdlDTP6937tGr1NShXTygHhlgobQ3_JELQEtZw5CpyuZyeb9OqM1S4SVfmbsVtYAzQ8Iw1DtBQIyThfkiRERh3nyJwkYckQf3jmJubBMulg-5RKd59WkvLKjpIoNn8T6D6XNGzuszioQGLd8F9AIACQm8tHaLrM_X7_oC1-6NGBuRkQUW2Vqo6xIuv9rmS4z5osBeVTVkkTyakys97vLGKVbXoye-0wJKQ6iNQjcDDmUCOg3Cn_Bnx7U"

def test_endpoints():
    """Test different ACRCloud endpoints with Personal Access Token"""
    
    # Test data (dummy audio)
    test_audio = b"dummy_audio_data"
    
    endpoints = [
        "https://identify-us-west-2.acrcloud.com/v1/identify",
        "https://console.acrcloud.com/api/v1/identify",
        "https://api.acrcloud.com/v1/identify"
    ]
    
    for endpoint in endpoints:
        print(f"\n=== Testing {endpoint} ===")
        
        # Test with Bearer token
        try:
            headers = {'Authorization': f'Bearer {token}'}
            files = {'sample': ('test.wav', test_audio, 'audio/wav')}
            data = {'data_type': 'audio', 'sample_bytes': len(test_audio)}
            
            response = requests.post(endpoint, headers=headers, files=files, data=data, timeout=10)
            print(f"Bearer Token - Status: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
        except Exception as e:
            print(f"Bearer Token - Error: {e}")
        
        # Test with access_token parameter
        try:
            files = {'sample': ('test.wav', test_audio, 'audio/wav')}
            data = {
                'data_type': 'audio', 
                'sample_bytes': len(test_audio),
                'access_token': token
            }
            
            response = requests.post(endpoint, files=files, data=data, timeout=10)
            print(f"Token Parameter - Status: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
        except Exception as e:
            print(f"Token Parameter - Error: {e}")

if __name__ == "__main__":
    print("Testing ACRCloud Personal Access Token...")
    test_endpoints()
