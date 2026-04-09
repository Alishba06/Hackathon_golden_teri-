"""
Debug - Check token from .env
"""

from pathlib import Path

VAULT_PATH = Path(__file__).parent.parent.resolve()
env_file = VAULT_PATH / "mcp_servers" / "facebook_mcp" / ".env"

print(f"Reading .env file: {env_file}")
print(f"File exists: {env_file.exists()}")
print()

if env_file.exists():
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
        print("File content:")
        print("-" * 60)
        print(content)
        print("-" * 60)
        
    # Parse token
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('FACEBOOK_ACCESS_TOKEN='):
                token = line.split('=', 1)[1].strip()
                print(f"\nToken length: {len(token)}")
                print(f"Token starts with: {token[:20]}...")
                print(f"Token ends with: ...{token[-20:]}")
                print(f"Token has newlines: {'\\n' in token}")
                break
