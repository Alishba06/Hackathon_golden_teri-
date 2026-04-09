#!/usr/bin/env python3
"""
Setup script for LinkedIn session
Opens browser for manual login to LinkedIn
"""

import sys
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright")
    print("Then run: playwright install chromium")
    sys.exit(1)


def setup_session(vault_path: str):
    """Open LinkedIn for manual login"""
    vault = Path(vault_path)
    session_path = vault / '.linkedin_session'
    
    print("LinkedIn Session Setup")
    print("=" * 40)
    print(f"Session will be saved to: {session_path}")
    print()
    print("Instructions:")
    print("1. A browser window will open with LinkedIn")
    print("2. Log in with your credentials")
    print("3. Complete any 2FA if enabled")
    print("4. Wait for your feed to load completely")
    print("5. Close the browser window when done")
    print()
    print("⚠️  Note: LinkedIn may show security warnings for automation.")
    print("   This is normal. Just complete the login normally.")
    print()
    input("Press Enter to continue...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            session_path,
            headless=False,  # Must be visible for login
            args=['--disable-blink-features=AutomationControlled']
        )
        
        page = browser.pages[0]
        print("\nOpening LinkedIn...")
        page.goto('https://www.linkedin.com/login', timeout=60000)
        
        print("\nWaiting for you to log in...")
        print("Close the browser window when your feed has loaded.")
        
        # Wait for user to close browser
        try:
            page.wait_for_event('close', timeout=600000)  # 10 minute timeout
        except:
            print("\nTimeout reached. Closing browser...")
        
        browser.close()
    
    print("\nSession saved successfully!")
    print(f"Session location: {session_path}")
    print()
    print("You can now run the LinkedIn Poster:")
    print(f"  python linkedin_poster.py --vault {vault_path} --post FILENAME.md")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Setup LinkedIn Session')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    args = parser.parse_args()
    
    setup_session(args.vault)
