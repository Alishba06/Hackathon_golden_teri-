#!/usr/bin/env python3
"""
Verify Plan Generator setup and configuration
"""

import sys
from pathlib import Path


def check_vault_structure(vault_path: str) -> bool:
    """Check if vault has required structure for plan generator"""
    vault = Path(vault_path)
    required_dirs = ['Plans', 'Needs_Action', 'Done', 'Logs']
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = vault / dir_name
        if dir_path.exists():
            print(f"✓ {dir_name}/ directory exists")
        else:
            print(f"✗ {dir_name}/ directory missing")
            all_exist = False
    
    return all_exist


def check_plan_generator() -> bool:
    """Check if plan_generator.py exists"""
    script_path = Path(__file__).parent / 'plan_generator.py'
    
    if script_path.exists():
        print(f"✓ plan_generator.py found")
        return True
    else:
        print(f"✗ plan_generator.py not found")
        return False


def check_templates() -> bool:
    """Check if SKILL.md with templates exists"""
    skill_path = Path(__file__).parent / 'SKILL.md'
    
    if skill_path.exists():
        content = skill_path.read_text()
        if 'TEMPLATES' in content or 'template' in content.lower():
            print(f"✓ Plan templates found in SKILL.md")
            return True
        print(f"✓ SKILL.md found (templates may be embedded)")
        return True
    else:
        print(f"✗ SKILL.md not found")
        return False


def main():
    print("Plan Generator - Verification")
    print("=" * 40)
    print()
    
    # Check vault structure if path provided
    vault_ok = True
    if len(sys.argv) > 1:
        vault_ok = check_vault_structure(sys.argv[1])
    else:
        print("Vault path not provided (usage: verify.py <vault_path>)")
        vault_ok = False
    
    print()
    
    # Check scripts
    script_ok = check_plan_generator()
    templates_ok = check_templates()
    
    print()
    
    # Summary
    if vault_ok and script_ok and templates_ok:
        print("✓ All checks passed! Ready to use Plan Generator.")
        print()
        print("Usage:")
        print("  Generate:  python plan_generator.py --vault <vault> --generate TASK_FILE.md")
        print("  List:      python plan_generator.py --vault <vault> --list")
        print("  Summary:   python plan_generator.py --vault <vault> --summary PLAN_FILE.md")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
