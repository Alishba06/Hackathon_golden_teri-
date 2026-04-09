"""
Get Page Access Token from User Token
"""

import requests
import json

USER_TOKEN = "EAANUND47HeABRIXTqcAQcPI5SAoWABLHnEjAay6hfAOiSxVQnCZAkKpZBBLIqm4z18XD9rZClG2ZA4S5H1x9HLmcBV6YLKsoZA1Tyr11uhE7rzoIe6RzTdbiJwQKUOKTXjqCAfbF716aLJnCdRgU8YZB3Bo5wtV7PfHsPBXSmX8phVz7AGJdYUDDInbeZAlFjNvNZALbjeZCkOknF7s37xmsesZC9GthmU7YkVc7aGVT47hag4uvMVWVxmpkvAGEqx3iF8ZBmEvg1eNGXppi4FJUt8TGvec"
PAGE_ID = "1066557246539517"
API_VERSION = "v18.0"

# Step 1: Get page access token
url = f"https://graph.facebook.com/{API_VERSION}/{PAGE_ID}"
params = {
    'fields': 'access_token',
    'access_token': USER_TOKEN
}

print("Getting Page Access Token...")
print(f"Page ID: {PAGE_ID}")
print()

try:
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    
    result = response.json()
    
    if 'access_token' in result:
        page_access_token = result['access_token']
        print("✅ Page Access Token Retrieved!")
        print()
        print(f"PAGE_ACCESS_TOKEN={page_access_token}")
        print()
        print("="*60)
        print("Copy this token to your .env file as FACEBOOK_ACCESS_TOKEN")
        print("="*60)
        
        # Test the page token
        print("\n\nTesting Page Token...")
        test_url = f"https://graph.facebook.com/{API_VERSION}/{PAGE_ID}/feed"
        test_params = {
            'access_token': page_access_token,
            'message': 'Test post from page access token'
        }
        
        test_response = requests.post(test_url, data=test_params, timeout=30)
        print(f"Post Test Status: {test_response.status_code}")
        
        if test_response.status_code == 200:
            test_result = test_response.json()
            print(f"✅ Post successful! Post ID: {test_result.get('id')}")
            
            # Delete the test post
            if 'id' in test_result:
                delete_url = f"https://graph.facebook.com/{API_VERSION}/{test_result['id']}"
                delete_params = {'access_token': page_access_token}
                requests.delete(delete_url, params=delete_params)
                print("   (Test post deleted)")
        else:
            print(f"❌ Post failed: {test_response.text[:200]}")
        
    else:
        print(f"❌ No access token in response: {json.dumps(result, indent=2)}")
        
except requests.exceptions.RequestException as e:
    print(f"❌ Error: {e}")
