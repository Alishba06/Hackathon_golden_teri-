#!/usr/bin/env python3
"""
Verify Scheduler setup and configuration
"""

import sys
import platform
from pathlib import Path


def check_vault_structure(vault_path: str) -> bool:
    """Check if vault has required structure for scheduler"""
    vault = Path(vault_path)
    required_dirs = ['Briefings', 'Logs', 'Needs_Action', 'Pending_Approval', 'Done']
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/ directory exists")
        else:
            print(f"✗ {dir_name}/ directory missing")
            all_exist = False
    
    return all_exist


def check_scheduler_script() -> bool:
    """Check if scheduler.py exists"""
    script_path = Path(__file__).parent / 'scheduler.py'
    
    if script_path.exists():
        print(f"✓ scheduler.py found")
        return True
    else:
        print(f"✗ scheduler.py not found")
        return False


def detect_os() -> str:
    """Detect operating system"""
    system = platform.system()
    if system == 'Windows':
        return 'Windows'
    elif system == 'Darwin':
        return 'macOS'
    else:
        return 'Linux'


def check_cron_available() -> bool:
    """Check if cron is available"""
    import subprocess
    try:
        result = subprocess.run(['which', 'crontab'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ crontab command available")
            return True
        else:
            print("✗ crontab command not found")
            return False
    except:
        print("✗ Cannot check crontab availability")
        return False


def check_windows_scheduler() -> bool:
    """Check if Windows Task Scheduler is available"""
    import subprocess
    try:
        result = subprocess.run(['which', 'schtasks'], capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print("✓ Windows Task Scheduler available")
            return True
        else:
            # Try PowerShell
            result = subprocess.run(
                ['powershell', '-Command', 'Get-ScheduledTask'],
                capture_output=True, text=True, timeout=10
            )
            if 'Available' in result.stdout or result.returncode == 0 or 'Access is denied' in result.stderr:
                # Access is denied means it exists but needs admin
                print("✓ Windows Task Scheduler available")
                return True
            print("✗ Windows Task Scheduler not available")
            return False
    except Exception as e:
        print(f"✗ Cannot check scheduler availability: {e}")
        return False


def main():
    print("Scheduler - Verification")
    print("=" * 40)
    print()
    
    # Detect OS
    os_name = detect_os()
    print(f"Operating System: {os_name}")
    print()
    
    # Check vault structure if path provided
    vault_ok = True
    if len(sys.argv) > 1:
        vault_ok = check_vault_structure(sys.argv[1])
    else:
        print("Vault path not provided (usage: verify.py <vault_path>)")
        vault_ok = False
    
    print()
    
    # Check script
    script_ok = check_scheduler_script()
    
    print()
    
    # Check scheduler availability
    scheduler_ok = False
    if os_name == 'Windows':
        scheduler_ok = check_windows_scheduler()
    else:
        scheduler_ok = check_cron_available()
    
    print()
    
    # Summary
    if vault_ok and script_ok and scheduler_ok:
        print("✓ All checks passed! Ready to use Scheduler.")
        print()
        print("Usage:")
        if os_name == 'Windows':
            print("  Generate tasks: python scheduler.py --vault <vault> --generate-windows")
            print("  Run task:       python scheduler.py --vault <vault> --task daily_briefing")
        else:
            print("  Generate cron:  python scheduler.py --vault <vault> --generate-cron")
            print("  Install cron:   python scheduler.py --vault <vault> --install-cron")
            print("  Run task:       python scheduler.py --vault <vault> --task daily_briefing")
        print()
        print("Available tasks:")
        print("  - daily_briefing")
        print("  - weekly_audit")
        print("  - process_needs_action")
        print("  - check_expired_approvals")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
