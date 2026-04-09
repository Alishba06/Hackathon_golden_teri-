#!/usr/bin/env python3
"""
Verify File Watcher setup and configuration
"""

import sys
from pathlib import Path


def check_watchdog_installed() -> bool:
    """Check if watchdog is installed"""
    try:
        import watchdog
        print(f"✓ watchdog installed (v{watchdog.__version__})")
        return True
    except ImportError:
        print("✗ watchdog not installed")
        print("  Run: pip install watchdog")
        return False


def check_vault_structure(vault_path: str) -> bool:
    """Check if vault has required structure for file watcher"""
    vault = Path(vault_path)
    required_dirs = ['Needs_Action', 'Logs', 'Files/Incoming']
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/ directory exists")
        else:
            print(f"✗ {dir_name}/ directory missing")
            all_exist = False
    
    return all_exist


def check_file_watcher_script() -> bool:
    """Check if file_watcher.py exists"""
    script_path = Path(__file__).parent / 'file_watcher.py'
    
    if script_path.exists():
        print(f"✓ file_watcher.py found")
        return True
    else:
        print(f"✗ file_watcher.py not found")
        return False


def check_permissions(vault_path: str) -> bool:
    """Check if we have read/write permissions"""
    vault = Path(vault_path)
    
    # Test write permission in Needs_Action
    test_dir = vault / 'Needs_Action'
    if test_dir.exists():
        try:
            test_file = test_dir / '.permission_test'
            test_file.write_text('test')
            test_file.unlink()
            print(f"✓ Needs_Action/ is writable")
            return True
        except (IOError, OSError) as e:
            print(f"✗ Needs_Action/ is not writable: {e}")
            return False
    return False


def main():
    print("File Watcher - Verification")
    print("=" * 40)
    print()
    
    # Check watchdog
    watchdog_ok = check_watchdog_installed()
    print()
    
    # Check vault structure if path provided
    vault_ok = True
    if len(sys.argv) > 1:
        vault_ok = check_vault_structure(sys.argv[1])
        print()
        perms_ok = check_permissions(sys.argv[1])
        vault_ok = vault_ok and perms_ok
    else:
        print("Vault path not provided (usage: verify.py <vault_path>)")
        vault_ok = False
    
    print()
    
    # Check script
    script_ok = check_file_watcher_script()
    
    print()
    
    # Summary
    if watchdog_ok and vault_ok and script_ok:
        print("✓ All checks passed! Ready to use File Watcher.")
        print()
        print("Usage:")
        print("  Start: python file_watcher.py --vault <vault_path>")
        print("  Watch custom folder: python file_watcher.py --vault <vault> --watch-folder /path/to/drops")
        print("  Stop: python file_watcher.py --vault <vault> --stop")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
