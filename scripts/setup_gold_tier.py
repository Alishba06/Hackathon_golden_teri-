"""
Gold Tier Setup Script

Automated setup for AI Employee Gold Tier:
- Installs Python dependencies
- Sets up Odoo Docker container
- Configures MCP servers
- Validates installation
- Creates necessary folders

Usage:
    python setup_gold_tier.py
    python setup_gold_tier.py --skip-docker
    python setup_gold_tier.py --verbose
"""

import subprocess
import sys
import os
from pathlib import Path
import argparse
import json
from datetime import datetime

# Colors for output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")

def print_success(text):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_warning(text):
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")

def print_info(text):
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def check_docker():
    """Check if Docker is installed and running."""
    try:
        result = subprocess.run(
            ['docker', '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print_success(f"Docker installed: {result.stdout.strip()}")
            return True
        else:
            print_error("Docker command failed")
            return False
    except FileNotFoundError:
        print_error("Docker not found. Please install Docker Desktop.")
        return False
    except subprocess.TimeoutExpired:
        print_error("Docker check timed out")
        return False


def check_docker_running():
    """Check if Docker daemon is running."""
    try:
        result = subprocess.run(
            ['docker', 'info'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print_success("Docker daemon is running")
            return True
        else:
            print_error("Docker daemon not running. Start Docker Desktop.")
            return False
    except Exception as e:
        print_error(f"Docker daemon check failed: {e}")
        return False


def install_python_dependencies():
    """Install Python dependencies from requirements.txt."""
    print_header("Installing Python Dependencies")
    
    vault_path = Path(__file__).parent.parent.resolve()
    requirements_file = vault_path / 'requirements.txt'
    
    if not requirements_file.exists():
        print_error(f"requirements.txt not found at {requirements_file}")
        return False
    
    try:
        # Upgrade pip first
        print_info("Upgrading pip...")
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'],
            check=True
        )
        
        # Install requirements
        print_info("Installing requirements...")
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
            check=True
        )
        
        print_success("Python dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to install dependencies: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def install_playwright():
    """Install Playwright browsers."""
    print_header("Installing Playwright Browsers")
    
    try:
        print_info("Installing Playwright...")
        subprocess.run(
            [sys.executable, '-m', 'playwright', 'install', 'chromium'],
            check=True
        )
        
        print_success("Playwright browsers installed")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to install Playwright: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def setup_odoo_docker(skip_docker=False):
    """Set up Odoo Docker container."""
    if skip_docker:
        print_warning("Skipping Odoo Docker setup (--skip-docker)")
        return True
    
    print_header("Setting Up Odoo Docker Container")
    
    docker_compose_file = Path(__file__).parent / 'docker-compose.yml'
    
    if not docker_compose_file.exists():
        print_error(f"docker-compose.yml not found at {docker_compose_file}")
        return False
    
    # Create necessary directories
    vault_path = Path(__file__).parent
    directories = ['odoo-data', 'odoo-addons', 'odoo-logs', 'postgres-data']
    
    for dir_name in directories:
        dir_path = vault_path / dir_name
        dir_path.mkdir(parents=True, exist_ok=True)
        print_info(f"Created directory: {dir_path}")
    
    try:
        # Start Odoo container
        print_info("Starting Odoo container...")
        subprocess.run(
            ['docker-compose', 'up', '-d', 'odoo'],
            cwd=str(vault_path),
            check=True
        )
        
        print_success("Odoo container started")
        print_info("Odoo will be available at http://localhost:8069")
        print_info("Initial startup may take 2-3 minutes")
        
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to start Odoo: {e}")
        print_warning("You can start Odoo manually later with: docker-compose up -d odoo")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        print_warning("You can start Odoo manually later")
        return False


def setup_mcp_servers():
    """Set up MCP servers (Odoo and Facebook)."""
    print_header("Setting Up MCP Servers")
    
    vault_path = Path(__file__).parent
    mcp_servers_path = vault_path / 'mcp_servers'
    
    if not mcp_servers_path.exists():
        print_error(f"MCP servers directory not found: {mcp_servers_path}")
        return False
    
    success = True
    
    # Setup Odoo MCP
    odoo_mcp_path = mcp_servers_path / 'odoo_mcp'
    if odoo_mcp_path.exists():
        print_info("Setting up Odoo MCP server...")
        try:
            subprocess.run(
                ['npm', 'install'],
                cwd=str(odoo_mcp_path),
                check=True,
                capture_output=True
            )
            print_success("Odoo MCP server dependencies installed")
        except Exception as e:
            print_error(f"Failed to setup Odoo MCP: {e}")
            success = False
    else:
        print_warning("Odoo MCP directory not found")
    
    # Setup Facebook MCP
    facebook_mcp_path = mcp_servers_path / 'facebook_mcp'
    if facebook_mcp_path.exists():
        print_info("Setting up Facebook MCP server...")
        try:
            subprocess.run(
                ['npm', 'install'],
                cwd=str(facebook_mcp_path),
                check=True,
                capture_output=True
            )
            print_success("Facebook MCP server dependencies installed")
        except Exception as e:
            print_error(f"Failed to setup Facebook MCP: {e}")
            success = False
    else:
        print_warning("Facebook MCP directory not found")
    
    return success


def create_env_files():
    """Create .env files from examples."""
    print_header("Creating Environment Files")
    
    vault_path = Path(__file__).parent
    mcp_servers_path = vault_path / 'mcp_servers'
    
    # Odoo MCP .env
    odoo_env_example = mcp_servers_path / 'odoo_mcp' / '.env.example'
    odoo_env = mcp_servers_path / 'odoo_mcp' / '.env'
    
    if odoo_env_example.exists() and not odoo_env.exists():
        odoo_env.write_text(odoo_env_example.read_text())
        print_info("Created: mcp_servers/odoo_mcp/.env")
        print_warning("  Please edit with your Odoo credentials")
    elif odoo_env.exists():
        print_success("Odoo MCP .env already exists")
    else:
        print_warning("Odoo MCP .env.example not found")
    
    # Facebook MCP .env
    facebook_env_example = mcp_servers_path / 'facebook_mcp' / '.env.example'
    facebook_env = mcp_servers_path / 'facebook_mcp' / '.env'
    
    if facebook_env_example.exists() and not facebook_env.exists():
        facebook_env.write_text(facebook_env_example.read_text())
        print_info("Created: mcp_servers/facebook_mcp/.env")
        print_warning("  Please edit with your Facebook credentials")
    elif facebook_env.exists():
        print_success("Facebook MCP .env already exists")
    else:
        print_warning("Facebook MCP .env.example not found")
    
    return True


def create_necessary_folders():
    """Create all necessary folders for Gold Tier."""
    print_header("Creating Folder Structure")
    
    vault_path = Path(__file__).parent
    
    folders = [
        'Briefings',
        'Accounting',
        'Invoices',
        'Queues/gmail',
        'Queues/odoo',
        'Queues/facebook',
        'Files/Incoming',
        'Archive folder created/Quarantine'
    ]
    
    for folder in folders:
        folder_path = vault_path / folder
        if not folder_path.exists():
            folder_path.mkdir(parents=True, exist_ok=True)
            print_success(f"Created: {folder}")
        else:
            print_info(f"Exists: {folder}")
    
    return True


def validate_installation():
    """Validate the Gold Tier installation."""
    print_header("Validating Installation")
    
    vault_path = Path(__file__).parent
    all_valid = True
    
    # Check Python dependencies
    print_info("Checking Python dependencies...")
    try:
        import requests
        import googleapiclient
        import playwright
        print_success("Core Python dependencies OK")
    except ImportError as e:
        print_error(f"Missing Python dependency: {e}")
        all_valid = False
    
    # Check Node.js
    print_info("Checking Node.js...")
    try:
        result = subprocess.run(
            ['node', '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print_success(f"Node.js installed: {result.stdout.strip()}")
        else:
            print_error("Node.js command failed")
            all_valid = False
    except Exception as e:
        print_error(f"Node.js check failed: {e}")
        all_valid = False
    
    # Check MCP servers
    print_info("Checking MCP servers...")
    mcp_servers_path = vault_path / 'mcp_servers'
    
    if (mcp_servers_path / 'odoo_mcp' / 'node_modules').exists():
        print_success("Odoo MCP server dependencies installed")
    else:
        print_warning("Odoo MCP server dependencies not installed")
    
    if (mcp_servers_path / 'facebook_mcp' / 'node_modules').exists():
        print_success("Facebook MCP server dependencies installed")
    else:
        print_warning("Facebook MCP server dependencies not installed")
    
    # Check Docker (optional)
    print_info("Checking Docker (optional)...")
    if check_docker():
        print_success("Docker available")
    else:
        print_warning("Docker not available - Odoo features will be limited")
    
    return all_valid


def print_next_steps():
    """Print next steps after installation."""
    print_header("Installation Complete! Next Steps:")
    
    print("""
1. CONFIGURE ODOO (if using Docker):
   - Wait 2-3 minutes for Odoo to start
   - Open http://localhost:8069
   - Complete Odoo setup wizard
   - Create API user and get API key
   - Edit: mcp_servers/odoo_mcp/.env

2. CONFIGURE FACEBOOK:
   - Create Facebook App at developers.facebook.com
   - Get Page Access Token
   - Edit: mcp_servers/facebook_mcp/.env

3. CONFIGURE GMAIL:
   python scripts/gmail_watcher.py . --auth

4. SETUP LINKEDIN:
   python scripts/linkedin_watcher.py . --setup

5. START ALL WATCHERS:
   python scripts/start_all_watchers.py .

6. GENERATE FIRST CEO BRIEFING:
   python scripts/generate_ceo_briefing.py .

7. TEST RALPH WIGGUM LOOP:
   python scripts/ralph_loop.py . instructions

For detailed documentation, see:
   GOLD_TIER_README.md
""")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='AI Employee Gold Tier Setup',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python setup_gold_tier.py              # Full setup
  python setup_gold_tier.py --skip-docker  # Skip Odoo Docker setup
  python setup_gold_tier.py -v           # Verbose output
        """
    )
    
    parser.add_argument(
        '--skip-docker',
        action='store_true',
        help='Skip Odoo Docker setup'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip validation step'
    )
    
    args = parser.parse_args()

    # Use parent directory of script as vault path
    vault_path = Path(__file__).parent.parent.resolve()

    print_header("AI Employee - Gold Tier Setup")
    print(f"Starting at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python: {sys.executable}")
    print(f"Vault: {vault_path}")
    
    # Track success
    all_success = True
    
    # Step 1: Create folders
    if not create_necessary_folders():
        all_success = False
    
    # Step 2: Install Python dependencies
    if not install_python_dependencies():
        all_success = False
    
    # Step 3: Install Playwright
    if not install_playwright():
        all_success = False
    
    # Step 4: Setup Odoo Docker
    if not setup_odoo_docker(skip_docker=args.skip_docker):
        if not args.skip_docker:
            print_warning("Odoo setup failed - you can retry later")
    
    # Step 5: Setup MCP servers
    if not setup_mcp_servers():
        all_success = False
    
    # Step 6: Create .env files
    if not create_env_files():
        all_success = False
    
    # Step 7: Validate installation
    if not args.skip_validation:
        if not validate_installation():
            print_warning("Some validation checks failed - see messages above")
    
    # Print next steps
    print_next_steps()
    
    if all_success:
        print_success("Gold Tier setup completed successfully!")
        return 0
    else:
        print_warning("Setup completed with some issues. Review messages above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
