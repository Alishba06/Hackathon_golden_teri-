#!/usr/bin/env python3
"""
Setup script for WhatsApp session
Opens browser for manual QR code scanning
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
    """Open WhatsApp Web for QR code scanning"""
    vault = Path(vault_path)
    session_path = vault / '.whatsapp_session'
    
    print("WhatsApp Session Setup")
    print("=" * 40)
    print(f"Session will be saved to: {session_path}")
    print()
    print("Instructions:")
    print("1. A browser window will open with WhatsApp Web")
    print("2. Scan the QR code with your phone:")
    print("   - Open WhatsApp on your phone")
    print("   - Go to Settings > Linked Devices")
    print("   - Tap 'Link a Device'")
    print("   - Point your camera at the QR code")
    print("3. Wait for WhatsApp to load completely")
    print("4. Close the browser window when done")
    print()
    input("Press Enter to continue...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            session_path,
            headless=False,  # Must be visible for QR scanning
            args=['--disable-blink-features=AutomationControlled']
        )
        
        page = browser.pages[0]
        print("\nOpening WhatsApp Web...")
        page.goto('https://web.whatsapp.com', timeout=60000)
        
        print("\nWaiting for you to scan QR code...")
        print("Close the browser window when WhatsApp has loaded completely.")
        
        # Wait for user to close browser
        try:
            page.wait_for_event('close', timeout=300000)  # 5 minute timeout
        except:
            print("\nTimeout reached. Closing browser...")
        
        browser.close()
    
    print("\nSession saved successfully!")
    print(f"Session location: {session_path}")
    print()
    print("You can now run the WhatsApp Watcher:")
    print(f"  python whatsapp_watcher.py --vault {vault_path}")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Setup WhatsApp Session')
    parser.add_argument('--vault', required=True, help='Path to Obsidian vault')
    args = parser.parse_args()
    
    setup_session(args.vault)
