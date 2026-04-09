#!/usr/bin/env python3
"""
WhatsApp Watcher - Monitor WhatsApp Web for keyword messages
Creates action files in /Needs_Action/ folder when keywords detected
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Set

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright")
    print("Then run: playwright install chromium")
    sys.exit(1)

# Default configuration
DEFAULT_CONFIG = {
    'check_interval': 30,
    'keywords': ['urgent', 'asap', 'invoice', 'payment', 'help', 'price', 'pricing', 'quote', 'order', 'deadline'],
    'session_timeout': 60000,  # 60 seconds
    'headless': True,
}

class WhatsAppWatcher:
    def __init__(self, vault_path: str, config: Optional[Dict] = None):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_path = self.vault_path / 'Logs'
        self.config = {**DEFAULT_CONFIG, **(config or {})}
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        # Session state
        self.session_path = self.vault_path / '.whatsapp_session'
        self.processed_file = self.vault_path / '.whatsapp_processed.json'
        self.processed_ids: Set[str] = self._load_processed_ids()
        
        # Setup logging
        self._setup_logging()
        
    def _setup_logging(self):
        log_file = self.logs_path / 'whatsapp.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s %(levelname)s %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def _load_processed_ids(self) -> Set[str]:
        """Load set of already processed message IDs"""
        if self.processed_file.exists():
            try:
                with open(self.processed_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('processed_ids', []))
            except (json.JSONDecodeError, IOError):
                pass
        return set()
        
    def _save_processed_ids(self):
        """Save processed message IDs to file"""
        # Keep only last 1000 IDs to prevent file growing indefinitely
        ids_list = list(self.processed_ids)[-1000:]
        with open(self.processed_file, 'w') as f:
            json.dump({'processed_ids': ids_list, 'updated': datetime.now().isoformat()}, f)
    
    def _check_keywords(self, text: str) -> List[str]:
        """Check if text contains any keywords, return list of found keywords"""
        text_lower = text.lower()
        found = [kw for kw in self.config['keywords'] if kw.lower() in text_lower]
        return found
    
    def _get_priority(self, keywords: List[str]) -> str:
        """Determine priority based on number of keywords"""
        if len(keywords) >= 2:
            return 'high'
        elif len(keywords) == 1:
            return 'medium'
        return 'low'
    
    def _create_action_file(self, message: Dict) -> Path:
        """Create markdown action file in Needs_Action folder"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        chat_name = message.get('chat_name', 'unknown').lower().replace(' ', '_')
        filename = f"WHATSAPP_{chat_name}_{timestamp}.md"
        filepath = self.needs_action / filename
        
        keywords = message.get('keywords', [])
        priority = self._get_priority(keywords)
        
        content = f"""---
type: whatsapp
from: {message.get('sender', 'Unknown')}
chat_id: {message.get('chat_id', 'unknown')}
chat_name: {chat_name}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
keywords: {json.dumps(keywords)}
---

## Message Content
{message.get('text', '')}

## Suggested Actions
- [ ] Review and respond
- [ ] Create plan if action needed
- [ ] Move to /Done when complete
"""
        
        filepath.write_text(content, encoding='utf-8')
        self.logger.info(f"Created action file: {filename}")
        return filepath
    
    def check_for_messages(self, page) -> List[Dict]:
        """Check for new messages with keywords"""
        messages = []
        
        try:
            # Wait for chat list to load
            page.wait_for_selector('[data-testid="chat-list"]', timeout=10000)
            
            # Find all chat items with unread indicators or recent messages
            chat_items = page.query_selector_all('[role="row"]')
            
            for chat in chat_items[:20]:  # Check first 20 chats
                try:
                    # Get chat name
                    chat_name_elem = chat.query_selector('[data-testid="default-user"] span[title]')
                    chat_name = chat_name_elem.get_attribute('title') if chat_name_elem else 'Unknown'
                    
                    # Get last message text
                    message_elem = chat.query_selector('[data-testid="conversation-info"] span')
                    if not message_elem:
                        message_elem = chat.query_selector('span[dir="auto"]')
                    
                    if message_elem:
                        message_text = message_elem.inner_text()
                        
                        # Check for keywords
                        keywords = self._check_keywords(message_text)
                        
                        if keywords:
                            # Generate a unique ID for this message
                            msg_id = f"{chat_name}_{message_text[:20]}_{int(time.time())}"
                            
                            if msg_id not in self.processed_ids:
                                messages.append({
                                    'chat_id': hash(chat_name),
                                    'chat_name': chat_name,
                                    'sender': chat_name,
                                    'text': message_text,
                                    'keywords': keywords,
                                    'timestamp': datetime.now()
                                })
                                self.processed_ids.add(msg_id)
                except Exception as e:
                    self.logger.debug(f"Error processing chat: {e}")
                    continue
                    
        except PlaywrightTimeout:
            self.logger.warning("Timeout waiting for chat list")
        except Exception as e:
            self.logger.error(f"Error checking messages: {e}")
        
        return messages
    
    def run(self, stop_event=None):
        """Main watcher loop"""
        self.logger.info("Starting WhatsApp Watcher")
        
        with sync_playwright() as p:
            # Launch browser with persistent context
            browser = p.chromium.launch_persistent_context(
                self.session_path,
                headless=self.config['headless'],
                args=['--disable-blink-features=AutomationControlled']
            )
            
            page = browser.pages[0]
            
            self.logger.info("Navigating to WhatsApp Web...")
            page.goto('https://web.whatsapp.com', timeout=60000)
            
            # Wait for WhatsApp to load
            try:
                page.wait_for_selector('[data-testid="chat-list"]', timeout=60000)
                self.logger.info("WhatsApp Web loaded successfully")
            except PlaywrightTimeout:
                self.logger.error("Timeout loading WhatsApp Web. Please scan QR code manually.")
                # Wait indefinitely for manual QR scan
                page.wait_for_selector('[data-testid="chat-list"]', timeout=0)
                self.logger.info("WhatsApp Web loaded after manual intervention")
            
            iteration = 0
            while True:
                if stop_event and stop_event.is_set():
                    self.logger.info("Stop signal received, shutting down...")
                    break
                
                try:
                    iteration += 1
                    self.logger.debug(f"Check iteration {iteration}")
                    
                    # Check for new messages
                    messages = self.check_for_messages(page)
                    
                    if messages:
                        self.logger.info(f"Found {len(messages)} new messages with keywords")
                        for msg in messages:
                            self._create_action_file(msg)
                        self._save_processed_ids()
                    
                    # Bring page to front to keep session alive
                    page.bring_to_front()
                    
                except Exception as e:
                    self.logger.error(f"Error in iteration {iteration}: {e}")
                
                # Wait before next check
                time.sleep(self.config['check_interval'])
            
            browser.close()
            self.logger.info("WhatsApp Watcher stopped")


def load_config(config_path: str) -> Optional[Dict]:
    """Load configuration from JSON file"""
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return json.load(f)
    return None


def main():
    parser = argparse.ArgumentParser(description='WhatsApp Monitor Watcher')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--config', help='Path to config.json')
    parser.add_argument('--interval', type=int, default=30, help='Check interval in seconds')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode')
    parser.add_argument('--stop', action='store_true', help='Stop running watcher')
    
    args = parser.parse_args()
    
    if args.stop:
        # Kill any running watchers
        import subprocess
        try:
            subprocess.run(['pkill', '-f', 'whatsapp_watcher'], check=False)
            print("WhatsApp Watcher stopped")
        except Exception as e:
            print(f"Error stopping watcher: {e}")
        return
    
    # Load config
    config = load_config(args.config) or {}
    if args.interval:
        config['check_interval'] = args.interval
    if args.headless:
        config['headless'] = True
    
    # Create and run watcher
    watcher = WhatsAppWatcher(args.vault, config)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nWatcher interrupted by user")
    except Exception as e:
        print(f"Watcher error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
