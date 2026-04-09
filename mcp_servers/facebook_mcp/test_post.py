"""
Test Facebook Post Creation
Run: python test_post.py
"""

import requests
import json
from pathlib import Path
from datetime import datetime

# Load configuration from .env
def load_config():
    config = {}
    env_file = Path('mcp_servers/facebook_mcp/.env')
    
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    
    return config

def create_test_post(config):
    """Create a test post on Facebook Page."""
    
    page_id = config.get('FACEBOOK_PAGE_ID')
    access_token = config.get('FACEBOOK_ACCESS_TOKEN')
    
    if not page_id or not access_token:
        print("❌ Error: Missing Facebook credentials in .env")
        return
    
    # Test post message
    message = f"""🤖 AI Employee Test Post

This is a test post from the AI Employee system!

Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

#AIEmployee #Automation #TestPost
"""
    
    # Facebook Graph API endpoint
    url = f"https://graph.facebook.com/v18.0/{page_id}/feed"
    
    params = {
        'access_token': access_token,
        'message': message,
        'published': 'false'  # Create as draft for approval
    }
    
    print("=== Facebook Test Post ===\n")
    print(f"Page ID: {page_id}")
    print(f"Message preview: {message[:100]}...")
    print(f"Status: Draft (not published)\n")
    print("Sending to Facebook API...\n")
    
    try:
        response = requests.post(url, data=params, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        if 'id' in result:
            print("✅ SUCCESS! Test post created.\n")
            print(f"Post ID: {result['id']}")
            print(f"\nNote: Post is saved as DRAFT and requires approval before publishing.")
            print(f"To publish, move the approval file to /Approved/ folder.")
        else:
            print("❌ Unexpected response:")
            print(json.dumps(result, indent=2))
            
    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: {e}")
        print("\nPossible issues:")
        print("  1. Access token expired or invalid")
        print("  2. Missing pages_manage_posts permission")
        print("  3. Page ID is incorrect")
        print("  4. Network/firewall blocking Facebook API")

if __name__ == '__main__':
    config = load_config()
    create_test_post(config)
