"""
Facebook Watcher - Gold Tier

Monitors Facebook Page and Instagram Business account for:
- New comments and messages requiring response
- Engagement spikes (viral posts)
- Negative sentiment comments (crisis detection)
- Direct messages with keywords

Usage:
    python facebook_watcher.py /path/to/vault
    python facebook_watcher.py /path/to/vault --once  # Run once, not continuous
    python facebook_watcher.py /path/to/vault -i 180  # Custom interval (seconds)
"""

import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

try:
    import requests
except ImportError:
    print("Error: requests library required. Install with: pip install requests")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@dataclass
class FacebookItem:
    """Represents a Facebook item to process."""
    item_type: str  # comment, message, post
    post_id: str
    content: str
    author: str
    created_time: str
    engagement: Dict
    sentiment: str = 'neutral'
    requires_action: bool = False
    action_reason: str = ''


class FacebookWatcher:
    """
    Facebook/Instagram watcher for AI Employee.
    
    Monitors social media for items requiring attention.
    """

    def __init__(self, vault_path: str, check_interval: int = 300):
        """
        Initialize Facebook watcher.
        
        Args:
            vault_path: Path to Obsidian vault root
            check_interval: Seconds between checks (default: 5 minutes)
        """
        self.vault_path = Path(vault_path).resolve()
        self.check_interval = check_interval
        self.logger = logging.getLogger('FacebookWatcher')
        
        # Folder paths
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        
        # Load configuration
        self.config = self._load_config()
        
        # Track processed items to avoid duplicates
        self.processed_comments = set()
        self.processed_posts = set()
        
        # Keywords that trigger alerts
        self.urgent_keywords = [
            'urgent', 'asap', 'complaint', 'angry', 'refund',
            'scam', 'fraud', 'terrible', 'worst', 'disappointed'
        ]
        
        self.business_keywords = [
            'price', 'cost', 'buy', 'purchase', 'invoice', 'payment',
            'service', 'hire', 'consulting', 'project', 'quote'
        ]
        
        self.logger.info(f'Facebook Watcher initialized for vault: {self.vault_path}')

    def _load_config(self) -> Dict:
        """Load Facebook configuration from .env or config file."""
        config = {
            'page_id': '',
            'access_token': '',
            'instagram_account_id': '',
            'api_version': 'v18.0'
        }
        
        # Try to load from mcp_servers/facebook_mcp/.env
        env_file = self.vault_path / 'mcp_servers' / 'facebook_mcp' / '.env'
        if env_file.exists():
            try:
                with open(env_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            key = key.strip().lower()
                            value = value.strip()
                            
                            if 'page_id' in key:
                                config['page_id'] = value
                            elif 'access_token' in key:
                                config['access_token'] = value
                            elif 'instagram' in key:
                                config['instagram_account_id'] = value
            except Exception as e:
                self.logger.warning(f'Could not load config: {e}')
        
        return config

    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make a request to Facebook Graph API."""
        if not self.config['access_token']:
            self.logger.error('Facebook access token not configured')
            return None
        
        url = f"https://graph.facebook.com/{self.config['api_version']}/{endpoint}"
        params = params or {}
        params['access_token'] = self.config['access_token']
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f'Facebook API request failed: {e}')
            return None

    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis based on keywords."""
        text_lower = text.lower()
        
        negative_words = [
            'bad', 'terrible', 'worst', 'hate', 'angry', 'disappointed',
            'complaint', 'refund', 'scam', 'fraud', 'awful', 'poor'
        ]
        
        positive_words = [
            'great', 'excellent', 'amazing', 'love', 'happy', 'satisfied',
            'recommend', 'best', 'wonderful', 'fantastic', 'good'
        ]
        
        negative_count = sum(1 for word in negative_words if word in text_lower)
        positive_count = sum(1 for word in positive_words if word in text_lower)
        
        if negative_count > positive_count:
            return 'negative'
        elif positive_count > negative_count:
            return 'positive'
        return 'neutral'

    def _check_requires_action(self, item: FacebookItem) -> bool:
        """Determine if an item requires action."""
        content_lower = item.content.lower()
        
        # Check for urgent keywords
        for keyword in self.urgent_keywords:
            if keyword in content_lower:
                item.requires_action = True
                item.action_reason = f'Urgent keyword detected: {keyword}'
                item.sentiment = 'negative'
                return True
        
        # Check for business opportunities
        for keyword in self.business_keywords:
            if keyword in content_lower:
                item.requires_action = True
                item.action_reason = f'Business keyword detected: {keyword}'
                return True
        
        # Check for negative sentiment (may need damage control)
        if item.sentiment == 'negative':
            item.requires_action = True
            item.action_reason = 'Negative sentiment detected'
            return True
        
        return False

    def get_page_comments(self) -> List[FacebookItem]:
        """Get recent comments on Facebook Page posts."""
        if not self.config['page_id']:
            self.logger.warning('Facebook Page ID not configured')
            return []
        
        # Get recent posts with comments
        endpoint = f"{self.config['page_id']}/feed"
        params = {
            'fields': 'id,message,created_time,comments.limit(10){id,from,message,created_time}',
            'limit': 5
        }
        
        data = self._make_request(endpoint, params)
        if not data or 'data' not in data:
            return []
        
        items = []
        for post in data['data']:
            post_id = post.get('id', '')
            
            # Skip if already processed
            if post_id in self.processed_posts:
                continue
            
            comments = post.get('comments', {}).get('data', [])
            
            for comment in comments:
                comment_id = comment.get('id', '')
                
                # Skip if already processed
                if comment_id in self.processed_comments:
                    continue
                
                content = comment.get('message', '')
                if not content:
                    continue
                
                author = comment.get('from', {}).get('name', 'Unknown')
                created_time = comment.get('created_time', '')
                
                item = FacebookItem(
                    item_type='comment',
                    post_id=post_id,
                    content=content,
                    author=author,
                    created_time=created_time,
                    engagement={'likes': 0},
                    sentiment=self._analyze_sentiment(content)
                )
                
                self._check_requires_action(item)
                items.append(item)
                
                # Mark as processed
                self.processed_comments.add(comment_id)
            
            # Mark post as processed
            self.processed_posts.add(post_id)
        
        return items

    def get_page_messages(self) -> List[FacebookItem]:
        """Get recent messages to Facebook Page."""
        if not self.config['page_id']:
            self.logger.warning('Facebook Page ID not configured')
            return []
        
        # Get conversations/messages
        endpoint = f"{self.config['page_id']}/conversations"
        params = {
            'fields': 'messages.limit(5){id,from,message,created_time}',
            'limit': 5
        }
        
        data = self._make_request(endpoint, params)
        if not data or 'data' not in data:
            return []
        
        items = []
        for conversation in data['data']:
            messages = conversation.get('messages', {}).get('data', [])
            
            for message in messages:
                message_id = message.get('id', '')
                
                # Skip if already processed
                if message_id in self.processed_comments:
                    continue
                
                content = message.get('message', '')
                if not content:
                    continue
                
                # Skip messages from page itself
                if message.get('from', {}).get('name') == self.config.get('page_name', ''):
                    continue
                
                author = message.get('from', {}).get('name', 'Unknown')
                created_time = message.get('created_time', '')
                
                item = FacebookItem(
                    item_type='message',
                    post_id=message_id,
                    content=content,
                    author=author,
                    created_time=created_time,
                    engagement={},
                    sentiment=self._analyze_sentiment(content)
                )
                
                self._check_requires_action(item)
                items.append(item)
                
                # Mark as processed
                self.processed_comments.add(message_id)
        
        return items

    def create_action_file(self, item: FacebookItem) -> Path:
        """Create action file in Needs_Action folder."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        item_type = item.item_type.upper()
        safe_author = item.author.replace(' ', '_')[:20]
        
        filename = f"FACEBOOK_{item_type}_{safe_author}_{timestamp}.md"
        filepath = self.needs_action / filename
        
        priority = 'high' if item.requires_action else 'medium'
        
        # Build suggested actions
        suggested_actions = []
        if item.item_type == 'comment':
            suggested_actions.append('- [ ] Review comment')
            if item.requires_action:
                suggested_actions.append('- [ ] Draft response (requires approval)')
            else:
                suggested_actions.append('- [ ] Like or reply if appropriate')
        elif item.item_type == 'message':
            suggested_actions.append('- [ ] Read full message')
            suggested_actions.append('- [ ] Draft response (requires approval)')
        
        content = f'''---
type: facebook_{item.item_type}
platform: Facebook
author: {item.author}
post_id: {item.post_id}
created_time: {item.created_time}
received: {datetime.now().isoformat()}
priority: {priority}
sentiment: {item.sentiment}
requires_action: {item.requires_action}
status: pending
---

# Facebook {item.item_type.title()} from {item.author}

## Content

{item.content}

## Details

- **Post ID:** {item.post_id}
- **Received:** {item.created_time}
- **Sentiment:** {item.sentiment.title()}
- **Requires Action:** {'Yes' if item.requires_action else 'No'}
'''
        
        if item.requires_action:
            content += f'''
## ⚠️ Action Required

**Reason:** {item.action_reason}

## Suggested Actions

{chr(10).join(suggested_actions)}

## Response Guidelines

- Be professional and courteous
- For complaints: Acknowledge, apologize, offer solution
- For business inquiries: Provide pricing info or schedule call
- All responses require approval before posting
'''
        else:
            content += f'''
## Suggested Actions

{chr(10).join(suggested_actions)}
'''
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file: {filename}')
        
        return filepath

    def log_activity(self, items: List[FacebookItem]):
        """Log Facebook activity."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'items_found': len(items),
            'items': [asdict(item) for item in items]
        }
        
        log_file = self.logs / f'facebook_{datetime.now().strftime("%Y%m%d")}.jsonl'
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')

    def check_for_updates(self) -> List[FacebookItem]:
        """Check for new Facebook activity."""
        self.logger.info('Checking Facebook for new activity...')
        
        all_items = []
        
        # Get comments
        comments = self.get_page_comments()
        all_items.extend(comments)
        self.logger.info(f'Found {len(comments)} new comments')
        
        # Get messages
        messages = self.get_page_messages()
        all_items.extend(messages)
        self.logger.info(f'Found {len(messages)} new messages')
        
        return all_items

    def run_once(self) -> int:
        """Run one check cycle."""
        items = self.check_for_updates()
        
        if items:
            # Create action files
            for item in items:
                self.create_action_file(item)
            
            # Log activity
            self.log_activity(items)
            
            self.logger.info(f'Processed {len(items)} Facebook items')
        else:
            self.logger.info('No new Facebook activity')
        
        return len(items)

    def run_continuous(self):
        """Run watcher continuously."""
        self.logger.info(f'Starting continuous Facebook monitoring (interval: {self.check_interval}s)')
        
        while True:
            try:
                self.run_once()
            except Exception as e:
                self.logger.error(f'Error in Facebook watcher: {e}')
            
            time.sleep(self.check_interval)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Facebook Watcher for AI Employee')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('-i', '--interval', type=int, default=300, help='Check interval in seconds')
    parser.add_argument('--once', action='store_true', help='Run once, not continuous')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    print(f'Facebook Watcher - Gold Tier')
    print(f'Vault: {vault_path}')
    print(f'Interval: {args.interval}s')
    print()
    
    watcher = FacebookWatcher(str(vault_path), args.interval)
    
    if args.once:
        count = watcher.run_once()
        print(f'Found {count} items')
    else:
        print('Watching for Facebook activity. Press Ctrl+C to stop.')
        print()
        watcher.run_continuous()


if __name__ == '__main__':
    main()
