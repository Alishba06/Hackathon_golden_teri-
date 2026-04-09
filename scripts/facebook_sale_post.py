"""
Create and Publish Facebook Post - AI Employee
Directly publishes a post about a sale to Facebook Page
"""

import requests
import json
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = Path(__file__).parent.parent.resolve()
PAGE_ID = "1066557246539517"
PAGE_NAME = "AI Employee Solutions"

# Load access token from .env
env_file = VAULT_PATH / "mcp_servers" / "facebook_mcp" / ".env"
ACCESS_TOKEN = ""

if env_file.exists():
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('FACEBOOK_ACCESS_TOKEN='):
                ACCESS_TOKEN = line.split('=', 1)[1].strip().replace('\n', '')
                break

API_VERSION = "v18.0"

# Post content - Sale announcement
POST_MESSAGE = """🔥 FLASH SALE ALERT! 🔥

Get exclusive deals on our products this week only! Don't miss out on amazing discounts.

✅ Limited time offers
✅ Best prices guaranteed
✅ Premium quality products

Visit our page for more details or send us a message to learn more!

#FlashSale #SpecialOffer #LimitedTime #AIEmployeeSolutions"""

def publish_to_facebook():
    """Publish post to Facebook Page."""
    
    url = f"https://graph.facebook.com/{API_VERSION}/{PAGE_ID}/feed"
    
    params = {
        'access_token': ACCESS_TOKEN,
        'message': POST_MESSAGE
    }
    
    print("Calling Facebook Graph API to publish...")
    
    try:
        response = requests.post(url, data=params, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        if 'id' in result:
            facebook_post_id = result['id']
            print(f"\n✅ SUCCESS! Post published to Facebook")
            print(f"   Facebook Post ID: {facebook_post_id}")
            return facebook_post_id
        else:
            print(f"\n❌ Unexpected response: {json.dumps(result, indent=2)}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ ERROR: {e}")
        return None

def log_activity(facebook_post_id):
    """Log publication in /Logs/ folder."""
    
    logs_folder = VAULT_PATH / "Logs"
    logs_folder.mkdir(parents=True, exist_ok=True)
    
    log_file = logs_folder / f"facebook_{datetime.now().strftime('%Y%m%d')}.jsonl"
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': 'published',
        'platform': 'facebook',
        'facebook_post_id': facebook_post_id,
        'page_id': PAGE_ID,
        'page_name': PAGE_NAME,
        'message': POST_MESSAGE,
        'status': 'published',
        'post_type': 'sale_announcement'
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    print(f"\n📋 Activity logged: {log_file}")

def save_confirmation(facebook_post_id):
    """Save confirmation file to /Done/ folder."""
    
    done_folder = VAULT_PATH / "Done"
    done_folder.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"FACEBOOK_SALE_POST_{timestamp}.md"
    filepath = done_folder / filename
    
    content = f'''---
type: facebook_post
platform: Facebook
page_id: {PAGE_ID}
page_name: {PAGE_NAME}
facebook_post_id: {facebook_post_id}
created: {datetime.now().isoformat()}
priority: medium
status: published
post_type: sale_announcement
---

# ✅ Facebook Sale Post - Published

## Post Content

{POST_MESSAGE}

## Publication Details

| Field | Value |
|-------|-------|
| **Page** | {PAGE_NAME} |
| **Page ID** | {PAGE_ID} |
| **Facebook Post ID** | {facebook_post_id} |
| **Published** | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |
| **Status** | ✅ Published |
| **Type** | Sale Announcement |

---

## ✅ Publication Complete

**This post has been successfully published to Facebook.**

### Post URL

View it at: https://www.facebook.com/{facebook_post_id}

---

## Activity Log

This action has been logged in `/Logs/facebook_{datetime.now().strftime('%Y%m%d')}.jsonl`
'''
    
    filepath.write_text(content, encoding='utf-8')
    print(f"\n📁 Confirmation saved: {filename}")
    
    return filepath

def main():
    """Main workflow."""
    print("\n")
    print("=" * 60)
    print("FACEBOOK SALE POST - DIRECT PUBLICATION")
    print("=" * 60)
    print(f"\nPage: {PAGE_NAME} (ID: {PAGE_ID})")
    print(f"\n📝 Post Content:\n")
    print(POST_MESSAGE)
    print("\n" + "-" * 60)
    
    # Step 1: Publish to Facebook
    facebook_post_id = publish_to_facebook()
    
    if not facebook_post_id:
        print("\n❌ Failed to publish to Facebook")
        return False
    
    # Step 2: Log activity
    log_activity(facebook_post_id)
    
    # Step 3: Save confirmation
    save_confirmation(facebook_post_id)
    
    # Summary
    print("\n" + "=" * 60)
    print("✅ SALE POST PUBLISHED SUCCESSFULLY")
    print("=" * 60)
    print(f"""
📊 Summary:

1. ✅ Post published to Facebook
   Facebook Post ID: {facebook_post_id}

2. ✅ Activity logged
   Log: Logs/facebook_{datetime.now().strftime('%Y%m%d')}.jsonl

3. ✅ Confirmation saved
   Location: Done/FACEBOOK_SALE_POST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎉 Your sale post is now LIVE on Facebook!

   View it at: https://www.facebook.com/{facebook_post_id}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
    
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
