"""
Gold Tier Verification Script

Verifies all Gold Tier components are properly installed and configured:
- Python dependencies
- Docker/Odoo setup
- MCP servers
- Watcher scripts
- Folder structure

Usage:
    python verify_gold_tier.py
    python verify_gold_tier.py --verbose
"""

import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime
import argparse


class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_check(name, passed, details=None):
    status = f"{Colors.OKGREEN}✓ PASS{Colors.ENDC}" if passed else f"{Colors.FAIL}✗ FAIL{Colors.ENDC}"
    print(f"  {status} - {name}")
    if details and not passed:
        print(f"         {Colors.WARNING}Details: {details}{Colors.ENDC}")
    return passed


def check_python_dependencies(verbose=False):
    """Check Python dependencies."""
    print(f"\n{Colors.BOLD}Python Dependencies:{Colors.ENDC}")
    
    dependencies = {
        'requests': 'Facebook watcher',
        'googleapiclient': 'Gmail watcher',
        'playwright': 'LinkedIn watcher',
        'dotenv': 'Configuration',
        'watchdog': 'File system watcher'
    }
    
    all_passed = True
    
    for package, purpose in dependencies.items():
        try:
            __import__(package)
            if print_check(f"{package} ({purpose})", True):
                pass
            else:
                all_passed = False
        except ImportError:
            print_check(f"{package} ({purpose})", False, "Package not installed")
            all_passed = False
    
    return all_passed


def check_node_dependencies(vault_path, verbose=False):
    """Check Node.js dependencies for MCP servers."""
    print(f"\n{Colors.BOLD}Node.js Dependencies (MCP Servers):{Colors.ENDC}")
    
    mcp_servers_path = vault_path / 'mcp_servers'
    all_passed = True
    
    # Check Odoo MCP
    odoo_mcp = mcp_servers_path / 'odoo_mcp'
    if odoo_mcp.exists():
        node_modules = odoo_mcp / 'node_modules'
        passed = node_modules.exists()
        print_check("Odoo MCP server dependencies", passed, 
                   "Run: cd mcp_servers/odoo_mcp && npm install" if not passed else None)
        all_passed = all_passed and passed
    else:
        print_check("Odoo MCP server", False, "Directory not found")
        all_passed = False
    
    # Check Facebook MCP
    facebook_mcp = mcp_servers_path / 'facebook_mcp'
    if facebook_mcp.exists():
        node_modules = facebook_mcp / 'node_modules'
        passed = node_modules.exists()
        print_check("Facebook MCP server dependencies", passed,
                   "Run: cd mcp_servers/facebook_mcp && npm install" if not passed else None)
        all_passed = all_passed and passed
    else:
        print_check("Facebook MCP server", False, "Directory not found")
        all_passed = False
    
    return all_passed


def check_docker(vault_path, verbose=False):
    """Check Docker and Odoo setup."""
    print(f"\n{Colors.BOLD}Docker & Odoo:{Colors.ENDC}")
    
    all_passed = True
    
    # Check Docker installed
    try:
        result = subprocess.run(
            ['docker', '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        passed = result.returncode == 0
        print_check("Docker installed", passed, 
                   "Install Docker Desktop" if not passed else None)
        all_passed = all_passed and passed
    except Exception as e:
        print_check("Docker installed", False, str(e))
        all_passed = False
        return all_passed  # Can't continue without Docker
    
    # Check Docker running
    try:
        result = subprocess.run(
            ['docker', 'info'],
            capture_output=True,
            text=True,
            timeout=10
        )
        passed = result.returncode == 0
        print_check("Docker daemon running", passed,
                   "Start Docker Desktop" if not passed else None)
        all_passed = all_passed and passed
    except Exception as e:
        print_check("Docker daemon running", False, str(e))
        all_passed = False
    
    # Check docker-compose.yml exists
    docker_compose = vault_path / 'docker-compose.yml'
    passed = docker_compose.exists()
    print_check("docker-compose.yml exists", passed,
               "File not found" if not passed else None)
    all_passed = all_passed and passed
    
    # Check Odoo container
    try:
        result = subprocess.run(
            ['docker-compose', 'ps'],
            cwd=str(vault_path),
            capture_output=True,
            text=True,
            timeout=10
        )
        passed = 'odoo' in result.stdout and 'Up' in result.stdout
        print_check("Odoo container running", passed,
                   "Run: docker-compose up -d odoo" if not passed else None)
        # This is optional, don't fail overall
    except Exception as e:
        print_check("Odoo container", False, str(e))
    
    return all_passed


def check_folder_structure(vault_path, verbose=False):
    """Check required folder structure."""
    print(f"\n{Colors.BOLD}Folder Structure:{Colors.ENDC}")
    
    required_folders = [
        'Needs_Action',
        'Done',
        'Pending_Approval',
        'Approved',
        'Rejected',
        'Plans',
        'Briefings',
        'Accounting',
        'Invoices',
        'Logs',
        'mcp_servers/odoo_mcp',
        'mcp_servers/facebook_mcp'
    ]
    
    all_passed = True
    
    for folder in required_folders:
        folder_path = vault_path / folder
        passed = folder_path.exists() and folder_path.is_dir()
        print_check(folder, passed, "Create folder" if not passed else None)
        all_passed = all_passed and passed
    
    return all_passed


def check_script_files(vault_path, verbose=False):
    """Check required script files exist."""
    print(f"\n{Colors.BOLD}Script Files:{Colors.ENDC}")
    
    scripts_path = vault_path / 'scripts'
    
    required_scripts = [
        'gmail_watcher.py',
        'linkedin_watcher.py',
        'facebook_watcher.py',
        'orchestrator.py',
        'generate_ceo_briefing.py',
        'audit_logger.py',
        'error_recovery.py',
        'ralph_loop.py',
        'setup_gold_tier.py'
    ]
    
    all_passed = True
    
    for script in required_scripts:
        script_path = scripts_path / script
        passed = script_path.exists()
        print_check(script, passed, "File not found" if not passed else None)
        all_passed = all_passed and passed
    
    return all_passed


def check_env_files(vault_path, verbose=False):
    """Check environment configuration files."""
    print(f"\n{Colors.BOLD}Configuration Files:{Colors.ENDC}")
    
    mcp_servers_path = vault_path / 'mcp_servers'
    
    all_passed = True
    
    # Check Odoo MCP .env
    odoo_env = mcp_servers_path / 'odoo_mcp' / '.env'
    if odoo_env.exists():
        content = odoo_env.read_text()
        # Check if it's still the example (has placeholder values)
        passed = 'your_api_key_here' not in content
        print_check("Odoo MCP .env configured", passed,
                   "Edit with your Odoo credentials" if not passed else None)
    else:
        print_check("Odoo MCP .env exists", False, "Copy from .env.example")
        all_passed = False
    
    # Check Facebook MCP .env
    facebook_env = mcp_servers_path / 'facebook_mcp' / '.env'
    if facebook_env.exists():
        content = facebook_env.read_text()
        passed = 'your_access_token_here' not in content
        print_check("Facebook MCP .env configured", passed,
                   "Edit with your Facebook credentials" if not passed else None)
    else:
        print_check("Facebook MCP .env exists", False, "Copy from .env.example")
        all_passed = False
    
    return all_passed


def check_documentation(vault_path, verbose=False):
    """Check documentation files."""
    print(f"\n{Colors.BOLD}Documentation:{Colors.ENDC}")
    
    required_docs = [
        'GOLD_TIER_README.md',
        'README.md',
        'Business_Goals.md',
        'Company_Handbook.md'
    ]
    
    all_passed = True
    
    for doc in required_docs:
        doc_path = vault_path / doc
        passed = doc_path.exists()
        print_check(doc, passed, "File not found" if not passed else None)
        all_passed = all_passed and passed
    
    return all_passed


def run_quick_tests(vault_path, verbose=False):
    """Run quick functional tests."""
    print(f"\n{Colors.BOLD}Quick Functional Tests:{Colors.ENDC}")
    
    all_passed = True
    
    # Test audit logger
    try:
        from scripts.audit_logger import AuditLogger
        logger = AuditLogger(str(vault_path))
        logger.log_system_event('verification', 'Gold tier verification test')
        print_check("Audit logger functional", True)
    except Exception as e:
        print_check("Audit logger functional", False, str(e))
        all_passed = False
    
    # Test error recovery
    try:
        from scripts.error_recovery import DegradationManager
        dm = DegradationManager(str(vault_path))
        health = dm.get_health_report()
        print_check("Error recovery system functional", True)
    except Exception as e:
        print_check("Error recovery system functional", False, str(e))
        all_passed = False
    
    # Test Ralph loop manager
    try:
        from scripts.ralph_loop import RalphLoopManager
        manager = RalphLoopManager(str(vault_path))
        status = manager.get_status()
        print_check("Ralph loop manager functional", True)
    except Exception as e:
        print_check("Ralph loop manager functional", False, str(e))
        all_passed = False
    
    # Test CEO briefing generator
    try:
        from scripts.generate_ceo_briefing import CEOBriefingGenerator
        generator = CEOBriefingGenerator(str(vault_path))
        # Don't actually generate, just check it loads
        print_check("CEO briefing generator importable", True)
    except Exception as e:
        print_check("CEO briefing generator importable", False, str(e))
        all_passed = False
    
    return all_passed


def generate_report(results, vault_path):
    """Generate verification report."""
    report_path = vault_path / 'Logs' / f'verification_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'results': results,
        'overall_passed': all(results.values())
    }
    
    report_path.write_text(json.dumps(report, indent=2))
    print(f"\n{Colors.OKCYAN}Report saved to: {report_path}{Colors.ENDC}")
    
    return report


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Gold Tier Verification')
    parser.add_argument('vault_path', nargs='?', default='.', help='Path to Obsidian vault')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    parser.add_argument('--report', action='store_true', help='Generate JSON report')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"{Colors.FAIL}Error: Vault path does not exist: {vault_path}{Colors.ENDC}")
        sys.exit(1)
    
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'AI Employee - Gold Tier Verification'.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"\nVault: {vault_path}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # Run checks
    results['python_dependencies'] = check_python_dependencies(args.verbose)
    results['node_dependencies'] = check_node_dependencies(vault_path, args.verbose)
    results['docker_odoo'] = check_docker(vault_path, args.verbose)
    results['folder_structure'] = check_folder_structure(vault_path, args.verbose)
    results['script_files'] = check_script_files(vault_path, args.verbose)
    results['env_files'] = check_env_files(vault_path, args.verbose)
    results['documentation'] = check_documentation(vault_path, args.verbose)
    results['functional_tests'] = run_quick_tests(vault_path, args.verbose)
    
    # Summary
    print(f"\n{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.BOLD}Summary:{Colors.ENDC}")
    
    passed = sum(results.values())
    total = len(results)
    
    for check, result in results.items():
        status = f"{Colors.OKGREEN}✓{Colors.ENDC}" if result else f"{Colors.FAIL}✗{Colors.ENDC}"
        print(f"  {status} {check.replace('_', ' ').title()}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} checks passed{Colors.ENDC}")
    
    # Generate report
    if args.report:
        report = generate_report(results, vault_path)
    
    if all(results.values()):
        print(f"\n{Colors.OKGREEN}{Colors.BOLD}✓ Gold Tier verification PASSED!{Colors.ENDC}")
        print("\nNext steps:")
        print("  1. Configure Odoo: Edit mcp_servers/odoo_mcp/.env")
        print("  2. Configure Facebook: Edit mcp_servers/facebook_mcp/.env")
        print("  3. Start watchers: python scripts/start_all_watchers.py .")
        print("  4. Generate briefing: python scripts/generate_ceo_briefing.py .")
        return 0
    else:
        print(f"\n{Colors.WARNING}{Colors.BOLD}⚠ Gold Tier verification has issues{Colors.ENDC}")
        print("\nPlease fix the failed checks above.")
        print("Run 'python scripts/setup_gold_tier.py' for automated setup.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
