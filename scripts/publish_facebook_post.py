"""
Publish Approved Facebook Post - AI Employee Workflow
Publishes the approved post to Facebook and completes the workflow
"""

import requests
import json
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = Path(__file__).parent.parent.resolve()
PAGE_ID = "1066557246539517"
ACCESS_TOKEN = "EAANUND47HeABRPTtUquGZAMBnQjETGyHRyTPeISHbPxU3a6ZCslxLWbQfbU0TgBaLU4Uv7WY6aESnmmCZCqPghqCg8fWytp0lGSE8s1u7fYy24oVkJvLNi5hIaq6DzakZCBjnukhdXRX5pTZCgprM2co6RUjbAZB5EHvo0bqjTmPXPZBZATOuhlCuupjUTxlWxrrXbRXP06SFsxfWZAMuL5IJlfRN76UGZBLf3nKOhHYvrmRMZD"
API_VERSION = "v18.0"

# Find the approved file
approved_folder = VAULT_PATH / "Approved"
done_folder = VAULT_PATH / "Done"
logs_folder = VAULT_PATH / "Logs"

# Ensure folders exist
done_folder.mkdir(parents=True, exist_ok=True)
logs_folder.mkdir(parents=True, exist_ok=True)

# Find the latest approved Facebook post
approved_files = sorted(approved_folder.glob("FACEBOOK_POST_*.md"), reverse=True)

if not approved_files:
    print("❌ No approved Facebook post found in /Approved/ folder")
    exit(1)

approved_file = approved_files[0]
print(f"\n📄 Found approved file: {approved_file.name}")

# Read the approved file to get post content
content = approved_file.read_text(encoding='utf-8')

# Extract post content from frontmatter
post_message = ""
in_post_content = False
for line in content.split('\n'):
    if line.strip() == 'post_content: |':
        in_post_content = True
        continue
    if in_post_content:
        if line.startswith('  '):
            post_message += line[2:]  # Remove indentation
        elif line.strip() == '':
            continue
        else:
            break

if not post_message:
    # Fallback: extract from markdown content
    if '## Post Content' in content:
        post_message = content.split('## Post Content')[1].split('##')[0].strip()

print(f"\n📝 Post Content:\n   {post_message}\n")

def publish_to_facebook():
    """Publish post to Facebook Page."""
    
    url = f"https://graph.facebook.com/{API_VERSION}/{PAGE_ID}/feed"
    
    params = {
        'access_token': ACCESS_TOKEN,
        'message': post_message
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
    
    log_file = logs_folder / f"facebook_{datetime.now().strftime('%Y%m%d')}.jsonl"
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': 'published',
        'platform': 'facebook',
        'facebook_post_id': facebook_post_id,
        'page_id': PAGE_ID,
        'page_name': 'AI Employee Solutions',
        'message': post_message,
        'status': 'published',
        'original_file': approved_file.name
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    print(f"\n📋 Activity logged: {log_file}")

def move_to_done(facebook_post_id):
    """Move file to /Done/ folder with updated status."""
    
    # Update the file content
    updated_content = content.replace(
        '| **Status** | ✅ Approved - Ready to Publish |',
        f'| **Status** | ✅ Published |\n| **Facebook Post ID** | {facebook_post_id} |'
    )
    
    updated_content = updated_content.replace(
        '## ✅ Approval Granted',
        '## ✅ Publication Complete'
    )
    
    updated_content = updated_content.replace(
        '- [ ] **Publish to Facebook** ← Next step',
        '- [x] **Publish to Facebook** ← Completed'
    )
    
    updated_content = updated_content.replace(
        'After successful publication, this file will be moved to `/Done/` folder.',
        f'**Published to Facebook:** {facebook_post_id}\n\nThis file has been moved to `/Done/` as proof of completion.'
    )
    
    # Write to Done folder
    done_file = done_folder / approved_file.name
    done_file.write_text(updated_content, encoding='utf-8')
    
    print(f"\n📁 File moved to /Done/: {done_file.name}")
    
    # Delete from Approved folder
    approved_file.unlink()
    print(f"   Removed from /Approved/")

def main():
    """Main workflow."""
    print("\n")
    print("=" * 60)
    print("FACEBOOK POST PUBLICATION")
    print("=" * 60)
    print(f"\nPage ID: {PAGE_ID}")
    print(f"Page Name: AI Employee Solutions")
    print(f"Approved File: {approved_file.name}\n")
    
    # Step 1: Publish to Facebook
    facebook_post_id = publish_to_facebook()
    
    if not facebook_post_id:
        print("\n❌ Failed to publish to Facebook. File remains in /Approved/")
        return False
    
    # Step 2: Log activity
    log_activity(facebook_post_id)
    
    # Step 3: Move to Done
    move_to_done(facebook_post_id)
    
    # Summary
    print("\n" + "=" * 60)
    print("✅ PUBLICATION WORKFLOW COMPLETE")
    print("=" * 60)
    print(f"""
📊 Summary:

1. ✅ Post published to Facebook
   Facebook Post ID: {facebook_post_id}
   URL: https://www.facebook.com/{facebook_post_id}

2. ✅ Activity logged
   Log: Logs/facebook_{datetime.now().strftime('%Y%m%d')}.jsonl

3. ✅ File moved to /Done/
   Location: Done/{approved_file.name}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎉 Your post is now LIVE on Facebook!

   View it at: https://www.facebook.com/{facebook_post_id}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
    
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
