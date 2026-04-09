#!/usr/bin/env python3
"""
Facebook Auto Poster - AI Employee
Automated scheduled posting to Facebook Page

Features:
- Posts from predefined content list
- Tracks which post was last published
- Logs success/failure
- Handles token errors gracefully
- Can be run on schedule (daily, weekly, etc.)

Usage:
    python scripts/fb_auto_poster.py
    
    Optional:
    python scripts/fb_auto_poster.py --test        # Test mode (no actual post)
    python scripts/fb_auto_poster.py --reset       # Reset to first post
    python scripts/fb_auto_poster.py --next        # Skip to next post
"""

import sys
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import List, Optional

# Configuration
VAULT_PATH = Path(__file__).parent.parent.resolve()
ENV_FILE = VAULT_PATH / "mcp_servers" / "facebook_mcp" / ".env"
CONTENT_FILE = VAULT_PATH / "scripts" / "facebook_posts_content.txt"
STATE_FILE = VAULT_PATH / "scripts" / ".fb_poster_state.json"
API_VERSION = "v18.0"


def load_env_file(env_path: Path) -> dict:
    """Load environment variables from .env file."""
    config = {}
    
    if not env_path.exists():
        print(f"❌ Error: .env file not found at: {env_path}")
        return config
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
    
    return config


def load_content_posts(content_path: Path) -> List[str]:
    """
    Load post content from text file.
    Each line is one post. Empty lines are skipped.
    """
    if not content_path.exists():
        print(f"❌ Error: Content file not found at: {content_path}")
        print()
        print("📝 Creating sample content file...")
        
        sample_content = """# Facebook Auto Poster - Content List
# Each line below is one post (empty lines are skipped)
# Lines starting with # are comments

🚀 Exciting news! We're launching new products this week. Stay tuned for amazing deals!

💼 Need help with your business accounting? Our AI Employee can automate your bookkeeping!

⭐ Customer satisfaction is our priority! Thank you for all your support and trust.

📊 Want to save time on invoices? Let our AI handle your accounting automatically.

🎯 New week, new goals! What are you working on this week?

🔥 Special offer! Get exclusive deals on our services. Message us for details!

💡 Did you know? Automation can save you 10+ hours per week on administrative tasks.

✅ Quality meets affordability. Check out our latest services today!

🌟 Thank you for 1000+ followers! We appreciate each and every one of you.

📈 Growing your business? Let AI handle the paperwork while you focus on growth!
"""
        
        content_path.write_text(sample_content, encoding='utf-8')
        print(f"✅ Created: {content_path}")
        print()
        print("📝 Edit this file with your own post content, then run again!")
        return []
    
    posts = []
    with open(content_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if line and not line.startswith('#'):
                posts.append(line)
    
    return posts


def load_state(state_path: Path) -> dict:
    """Load poster state (tracks last posted index)."""
    if not state_path.exists():
        return {'last_post_index': -1, 'total_posts': 0, 'last_run': None}
    
    try:
        with open(state_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {'last_post_index': -1, 'total_posts': 0, 'last_run': None}


def save_state(state_path: Path, state: dict):
    """Save poster state."""
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with open(state_path, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)


def post_to_facebook(page_id: str, access_token: str, message: str) -> dict:
    """Post to Facebook Page using Graph API."""
    url = f"https://graph.facebook.com/{API_VERSION}/{page_id}/feed"
    
    params = {
        'access_token': access_token,
        'message': message
    }
    
    try:
        response = requests.post(url, data=params, timeout=30)
        response.raise_for_status()
        return {'success': True, 'data': response.json()}
    except requests.exceptions.RequestException as e:
        error_response = getattr(e, 'response', None)
        if error_response:
            try:
                error_data = error_response.json()
                return {
                    'success': False,
                    'error': error_data.get('error', {}),
                    'error_code': error_data.get('error', {}).get('code', 'Unknown')
                }
            except:
                return {'success': False, 'error': {'message': str(e)}, 'error_code': 'Unknown'}
        return {'success': False, 'error': {'message': str(e)}, 'error_code': 'Network'}


def log_post(logs_folder: Path, page_id: str, post_id: str, message: str, status: str, error: str = None):
    """Log post activity."""
    logs_folder.mkdir(parents=True, exist_ok=True)
    log_file = logs_folder / f"facebook_auto_{datetime.now().strftime('%Y%m%d')}.jsonl"
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'action': 'auto_post',
        'platform': 'facebook',
        'facebook_post_id': post_id,
        'page_id': page_id,
        'message': message[:200],  # Truncate long messages
        'status': status,
        'error': error
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry) + '\n')


def main():
    """Main entry point."""
    print()
    print("=" * 70)
    print("FACEBOOK AUTO POSTER - AI Employee")
    print("=" * 70)
    print()
    
    # Parse arguments
    test_mode = '--test' in sys.argv
    reset_mode = '--reset' in sys.argv
    next_mode = '--next' in sys.argv
    
    # Load configuration
    config = load_env_file(ENV_FILE)
    page_id = config.get('FACEBOOK_PAGE_ID')
    access_token = config.get('FACEBOOK_ACCESS_TOKEN')
    
    if not page_id or not access_token:
        print("❌ Error: Missing Facebook credentials in .env file")
        sys.exit(1)
    
    print(f"📄 Page ID: {page_id}")
    print(f"📝 Content File: {CONTENT_FILE}")
    print(f"📊 State File: {STATE_FILE}")
    print()
    
    # Load content posts
    posts = load_content_posts(CONTENT_FILE)
    
    if not posts:
        if not CONTENT_FILE.exists():
            sys.exit(1)
        print("⚠️  No posts found in content file. Add content and try again.")
        sys.exit(1)
    
    print(f"📚 Total Posts Available: {len(posts)}")
    
    # Load state
    state = load_state(STATE_FILE)
    state['total_posts'] = len(posts)
    
    if reset_mode:
        state['last_post_index'] = -1
        state['last_run'] = None
        save_state(STATE_FILE, state)
        print("✅ State reset. Next post will start from beginning.")
        print()
    
    # Determine which post to publish
    current_index = state['last_post_index'] + 1
    
    if next_mode:
        current_index += 1
    
    # Loop back to start if we've reached the end
    if current_index >= len(posts):
        current_index = 0
        print("🔄 Reached end of content list. Starting from beginning...")
        print()
    
    # Get the post content
    post_message = posts[current_index]
    
    print(f"📝 Next Post (#{current_index + 1}/{len(posts)}):")
    print("-" * 70)
    print(f"   {post_message}")
    print("-" * 70)
    print()
    
    # Test mode - don't actually post
    if test_mode:
        print("🧪 TEST MODE - No post will be made")
        print()
        print("✅ Test successful! Ready to post.")
        state['last_post_index'] = current_index
        state['last_run'] = datetime.now().isoformat()
        save_state(STATE_FILE, state)
        print()
        sys.exit(0)
    
    # Post to Facebook
    print("⏳ Posting to Facebook...")
    print()
    
    result = post_to_facebook(page_id, access_token, post_message)
    
    logs_folder = VAULT_PATH / "Logs"
    
    if result['success']:
        post_id = result['data'].get('id', 'Unknown')
        
        print("✅ SUCCESS!")
        print()
        print(f"📊 Facebook Post ID: {post_id}")
        print(f"🔗 View Post: https://www.facebook.com/{post_id}")
        print()
        
        # Update state
        state['last_post_index'] = current_index
        state['last_run'] = datetime.now().isoformat()
        save_state(STATE_FILE, state)
        
        # Log success
        log_post(logs_folder, page_id, post_id, post_message, 'published')
        
        print(f"📋 Activity logged: {logs_folder / 'facebook_auto_' + datetime.now().strftime('%Y%m%d') + '.jsonl'}")
        print()
        print(f"💡 Next post will be: #{current_index + 2}/{len(posts)}")
        
    else:
        error = result['error']
        error_code = result.get('error_code', 'Unknown')
        error_message = error.get('message', 'Unknown error')
        
        print("❌ FAILED!")
        print()
        print(f"Error Code: {error_code}")
        print(f"Message: {error_message}")
        print()
        
        # Provide troubleshooting help
        if error_code == 190:
            print("💡 Token expired! Run this to get a new token:")
            print("   python scripts/get_page_token.py")
            print("   Then update .env with the new token")
        elif error_code == 200:
            print("💡 Permission issue. Check your token has:")
            print("   - pages_manage_posts")
            print("   - pages_read_engagement")
        else:
            print("💡 Check your Facebook credentials and internet connection")
        
        # Log failure
        log_post(logs_folder, page_id, 'N/A', post_message, 'failed', error_message)
        
        print()
        print("⚠️  Post index NOT updated. Will retry this post next time.")
        save_state(STATE_FILE, state)
        
        print()
        sys.exit(1)
    
    print("=" * 70)
    print("✅ AUTO POST COMPLETE")
    print("=" * 70)
    print()


if __name__ == '__main__':
    main()
