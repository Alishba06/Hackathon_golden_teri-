"""
Debug Facebook API error
"""

import requests
import json

PAGE_ID = "1066557246539517"
ACCESS_TOKEN = "EAANUND47HeABRIXTqcAQcPI5SAoWABLHnEjAay6hfAOiSxVQnCZAkKpZBBLIqm4z18XD9rZClG2ZA4S5H1x9HLmcBV6YLKsoZA1Tyr11uhE7rzoIe6RzTdbiJwQKUOKTXjqCAfbF716aLJnCdRgU8YZB3Bo5wtV7PfHsPBXSmX8phVz7AGJdYUDDInbeZAlFjNvNZALbjeZCkOknF7s37xmsesZC9GthmU7YkVc7aGVT47hag4uvMVWVxmpkvAGEqx3iF8ZBmEvg1eNGXppi4FJUt8TGvec"
API_VERSION = "v18.0"

POST_MESSAGE = "🚀 New Product Launch! Check out our latest product and enjoy exclusive offers this week. Visit our page for details!"

url = f"https://graph.facebook.com/{API_VERSION}/{PAGE_ID}/feed"

params = {
    'access_token': ACCESS_TOKEN,
    'message': POST_MESSAGE
}

print("Facebook API Request:")
print(f"  URL: {url}")
print(f"  Message: {POST_MESSAGE[:50]}...")
print()

try:
    response = requests.post(url, data=params, timeout=30)
    print(f"Status Code: {response.status_code}")
    print()
    
    # Try to parse error
    try:
        error_data = response.json()
        print("Response:")
        print(json.dumps(error_data, indent=2))
        
        if 'error' in error_data:
            print()
            print("Error Details:")
            print(f"  Type: {error_data['error'].get('type', 'N/A')}")
            print(f"  Code: {error_data['error'].get('code', 'N/A')}")
            print(f"  Message: {error_data['error'].get('message', 'N/A')}")
            print(f"  Error Subcode: {error_data['error'].get('fbtrace_id', 'N/A')}")
    except:
        print(f"Raw Response: {response.text[:500]}")
        
except Exception as e:
    print(f"Exception: {e}")

# Also test token validity
print("\n" + "="*50)
print("Testing Token Validity...")
print("="*50)

debug_url = f"https://graph.facebook.com/{API_VERSION}/debug_token"
debug_params = {
    'input_token': ACCESS_TOKEN,
    'access_token': ACCESS_TOKEN
}

try:
    response = requests.get(debug_url, params=debug_params, timeout=30)
    print(f"Debug Token Status: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        print("\nToken Info:")
        print(json.dumps(token_data, indent=2))
except Exception as e:
    print(f"Debug Error: {e}")
