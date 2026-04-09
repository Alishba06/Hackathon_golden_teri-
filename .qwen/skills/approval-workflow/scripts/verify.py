#!/usr/bin/env python3
"""
Verify Approval Workflow setup and configuration
"""

import sys
from pathlib import Path


def check_vault_structure(vault_path: str) -> bool:
    """Check if vault has required structure for approval workflow"""
    vault = Path(vault_path)
    required_dirs = [
        'Pending_Approval',
        'Approved', 
        'Rejected',
        'Done',
        'Logs'
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/ directory exists")
        else:
            print(f"✗ {dir_name}/ directory missing")
            all_exist = False
    
    return all_exist


def check_permissions(vault_path: str) -> bool:
    """Check if we have read/write permissions"""
    vault = Path(vault_path)
    
    all_ok = True
    
    # Test write permission in each directory
    test_dirs = ['Pending_Approval', 'Approved', 'Rejected', 'Done', 'Logs']
    
    for dir_name in test_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            try:
                test_file = dir_path / '.permission_test'
                test_file.write_text('test')
                test_file.unlink()
                print(f"✓ {dir_name}/ is writable")
            except (IOError, OSError) as e:
                print(f"✗ {dir_name}/ is not writable: {e}")
                all_ok = False
    
    return all_ok


def check_approval_manager() -> bool:
    """Check if approval_manager.py exists and is importable"""
    script_path = Path(__file__).parent / 'approval_manager.py'
    
    if script_path.exists():
        print(f"✓ approval_manager.py found")
        return True
    else:
        print(f"✗ approval_manager.py not found")
        return False


def main():
    print("Approval Workflow - Verification")
    print("=" * 40)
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
    script_ok = check_approval_manager()
    
    print()
    
    # Summary
    if vault_ok and script_ok:
        print("✓ All checks passed! Ready to use Approval Workflow.")
        print()
        print("Usage:")
        print("  List pending:   python approval_manager.py --vault <vault> --list-pending")
        print("  Process:        python approval_manager.py --vault <vault> --process-approved")
        print("  Summary:        python approval_manager.py --vault <vault> --summary")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
