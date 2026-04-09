#!/usr/bin/env python3
"""
Verify WhatsApp Watcher dependencies and configuration
"""

import sys
import subprocess
from pathlib import Path


def check_playwright() -> bool:
    """Check if Playwright is installed"""
    try:
        import playwright
        print("✓ Playwright installed")
        return True
    except ImportError:
        print("✗ Playwright not installed")
        print("  Run: pip install playwright")
        return False


def check_browser_installed() -> bool:
    """Check if Chromium browser is installed"""
    try:
        result = subprocess.run(
            ['playwright', 'install', '--dry-run', 'chromium'],
            capture_output=True,
            text=True
        )
        if 'is already installed' in result.stdout or result.returncode == 0:
            print("✓ Chromium browser installed")
            return True
        else:
            print("✗ Chromium browser not installed")
            print("  Run: playwright install chromium")
            return False
    except Exception as e:
        print(f"✗ Error checking browser: {e}")
        return False


def check_vault_structure(vault_path: str) -> bool:
    """Check if vault has required structure"""
    vault = Path(vault_path)
    required_dirs = ['Needs_Action', 'Logs', 'Done']
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/ directory exists")
        else:
            print(f"✗ {dir_name}/ directory missing")
            all_exist = False
    
    return all_exist


def main():
    print("WhatsApp Monitor - Verification")
    print("=" * 40)
    print()
    
    # Check dependencies
    playwright_ok = check_playwright()
    browser_ok = check_browser_installed()
    print()
    
    # Check vault structure if path provided
    vault_ok = True
    if len(sys.argv) > 1:
        vault_ok = check_vault_structure(sys.argv[1])
    else:
        print("Vault path not provided (usage: verify.py <vault_path>)")
    
    print()
    
    # Summary
    if playwright_ok and browser_ok and vault_ok:
        print("✓ All checks passed! Ready to run WhatsApp Watcher.")
        print()
        print("Next steps:")
        print("1. Setup session: python scripts/setup-session.py --vault <vault_path>")
        print("2. Start watcher: python whatsapp_watcher.py --vault <vault_path>")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
