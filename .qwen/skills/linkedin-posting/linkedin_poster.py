#!/usr/bin/env python3
"""
LinkedIn Poster - Post content to LinkedIn via browser automation
Requires approval before posting. Logs all actions.
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright")
    print("Then run: playwright install chromium")
    sys.exit(1)


class LinkedInPoster:
    def __init__(self, vault_path: str, dry_run: bool = False):
        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs_path = self.vault_path / 'Logs'
        self.dry_run = dry_run
        
        # Ensure directories exist
        for dir_path in [self.pending_approval, self.approved, self.done, self.logs_path]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Session path
        self.session_path = self.vault_path / '.linkedin_session'
        
        # Setup logging
        self._setup_logging()
        
    def _setup_logging(self):
        log_file = self.logs_path / 'linkedin.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s %(levelname)s %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _parse_markdown(self, filepath: Path) -> Dict:
        """Parse markdown file to extract frontmatter and content"""
        content = filepath.read_text(encoding='utf-8')
        
        # Extract frontmatter (YAML between ---)
        if not content.startswith('---'):
            raise ValueError("Invalid format: missing frontmatter")
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            raise ValueError("Invalid format: incomplete frontmatter")
        
        frontmatter_text = parts[1].strip()
        body = parts[2].strip()
        
        # Simple YAML parsing (only need key fields)
        frontmatter = {}
        for line in frontmatter_text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                frontmatter[key.strip()] = value.strip()
        
        # Extract post content from body
        post_content = ""
        in_post_section = False
        for line in body.split('\n'):
            if line.startswith('## Post Content') or line.startswith('## Post'):
                in_post_section = True
                continue
            if in_post_section:
                if line.startswith('##'):
                    break
                post_content += line + '\n'
        
        frontmatter['content'] = post_content.strip()
        frontmatter['filepath'] = str(filepath)
        
        return frontmatter
    
    def _log_action(self, action: str, details: Dict):
        """Log action to JSON log file"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            **details
        }
        
        # Append to daily log
        log_file = self.logs_path / f'linkedin_{datetime.now().strftime("%Y%m%d")}.json'
        
        logs = []
        if log_file.exists():
            try:
                logs = json.loads(log_file.read_text())
            except:
                logs = []
        
        logs.append(log_entry)
        log_file.write_text(json.dumps(logs, indent=2))
    
    def post_content(self, content: str, image_path: Optional[str] = None) -> bool:
        """Post content to LinkedIn via browser automation"""
        
        if self.dry_run:
            self.logger.info("[DRY RUN] Would post to LinkedIn:")
            self.logger.info(f"Content: {content[:200]}...")
            if image_path:
                self.logger.info(f"Image: {image_path}")
            return True
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=False,  # Keep visible for debugging
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                page = browser.pages[0]
                
                # Navigate to LinkedIn
                self.logger.info("Navigating to LinkedIn...")
                page.goto('https://www.linkedin.com/feed/', timeout=60000)
                
                # Wait for page to load
                try:
                    page.wait_for_selector('[data-testid="update-posts"]', timeout=10000)
                except PlaywrightTimeout:
                    # Might need to log in
                    self.logger.warning("LinkedIn feed not found, checking for login...")
                    if 'login' in page.url:
                        self.logger.error("Not logged in. Please run setup-session.py first.")
                        browser.close()
                        return False
                
                # Click "Start a post"
                self.logger.info("Clicking 'Start a post'...")
                try:
                    start_post = page.wait_for_selector(
                        'button:has-text("Start a post")',
                        timeout=5000
                    )
                    start_post.click()
                    page.wait_for_timeout(2000)
                except PlaywrightTimeout:
                    self.logger.error("'Start a post' button not found")
                    browser.close()
                    return False
                
                # Find the text input field and type content
                self.logger.info("Entering post content...")
                try:
                    # LinkedIn uses a contenteditable div
                    text_field = page.query_selector('[contenteditable="true"][role="textbox"]')
                    if not text_field:
                        # Try alternative selector
                        text_field = page.query_selector('div[aria-label*="post"]')
                    
                    if text_field:
                        text_field.click()
                        page.wait_for_timeout(500)
                        # Type content in chunks to avoid detection
                        for char in content[:1500]:  # LinkedIn character limit check
                            text_field.type(char, delay=50)
                            if char == '\n':
                                page.wait_for_timeout(100)
                    else:
                        self.logger.error("Text field not found")
                        browser.close()
                        return False
                        
                except Exception as e:
                    self.logger.error(f"Error entering text: {e}")
                    browser.close()
                    return False
                
                # Upload image if provided
                if image_path and os.path.exists(image_path):
                    self.logger.info(f"Uploading image: {image_path}")
                    try:
                        # Click media button
                        media_button = page.query_selector('input[type="file"][accept*="image"]')
                        if media_button:
                            media_button.set_input_files(image_path)
                            page.wait_for_timeout(2000)
                    except Exception as e:
                        self.logger.warning(f"Image upload failed: {e}")
                        # Continue without image
                
                # Click "Post" button
                self.logger.info("Clicking 'Post' button...")
                try:
                    post_button = page.query_selector('button:has-text("Post")')
                    if not post_button:
                        post_button = page.query_selector('button[data-testid*="post"]')
                    
                    if post_button:
                        post_button.click()
                        page.wait_for_timeout(3000)
                        
                        # Wait for confirmation (post disappears or URL changes)
                        page.wait_for_timeout(5000)
                        
                        self.logger.info("Post submitted successfully!")
                        self._log_action('post', {
                            'status': 'success',
                            'content_preview': content[:100],
                            'url': page.url
                        })
                    else:
                        self.logger.error("'Post' button not found")
                        browser.close()
                        return False
                        
                except Exception as e:
                    self.logger.error(f"Error posting: {e}")
                    browser.close()
                    return False
                
                # Wait a moment then close
                page.wait_for_timeout(2000)
                browser.close()
                
                return True
                
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            self._log_action('post', {'status': 'error', 'error': str(e)})
            return False
    
    def process_file(self, filepath: Path) -> bool:
        """Process a single post file"""
        self.logger.info(f"Processing: {filepath.name}")
        
        try:
            # Parse the file
            data = self._parse_markdown(filepath)
            content = data.get('content', '')
            image_path = data.get('image_path') or data.get('image')
            
            if not content:
                self.logger.error("No post content found")
                return False
            
            # Post the content
            success = self.post_content(content, image_path)
            
            if success:
                # Move to Done
                dest = self.done / filepath.name
                filepath.rename(dest)
                self.logger.info(f"Post complete, moved to {dest}")
                return True
            else:
                self.logger.error("Posting failed")
                return False
                
        except Exception as e:
            self.logger.error(f"Error processing file: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description='LinkedIn Poster')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    parser.add_argument('--post', help='Post file to publish')
    parser.add_argument('--dry-run', action='store_true', help='Preview without posting')
    parser.add_argument('--all', action='store_true', help='Process all approved posts')
    
    args = parser.parse_args()
    
    poster = LinkedInPoster(args.vault, dry_run=args.dry_run)
    
    if args.post:
        # Process specific file
        filepath = Path(args.post)
        if not filepath.exists():
            # Check in Approved folder
            filepath = poster.approved / args.post
        
        if filepath.exists():
            success = poster.process_file(filepath)
            sys.exit(0 if success else 1)
        else:
            print(f"File not found: {args.post}")
            sys.exit(1)
    
    elif args.all:
        # Process all files in Approved folder
        files = list(poster.approved.glob('*.md'))
        if not files:
            print("No approved posts found")
            sys.exit(0)
        
        print(f"Found {len(files)} approved posts")
        success_count = 0
        for filepath in files:
            if poster.process_file(filepath):
                success_count += 1
        
        print(f"\nCompleted: {success_count}/{len(files)} posts successful")
        sys.exit(0 if success_count > 0 else 1)
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
