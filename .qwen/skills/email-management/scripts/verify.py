#!/usr/bin/env python3
"""
Verify Email MCP Server is running
"""

import urllib.request
import urllib.error
import sys
import json

def verify_server(url: str = "http://localhost:8707") -> bool:
    """Check if Email MCP server is responding"""
    try:
        # Try to list tools (basic health check)
        req = urllib.request.Request(f"{url}/tools/list")
        with urllib.request.urlopen(req, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))
            if 'tools' in result:
                tool_names = [t.get('name', '') for t in result['tools']]
                print("✓ Email MCP server running")
                print(f"  Available tools: {', '.join(tool_names)}")
                return True
            else:
                print("✗ Server responded but no tools found")
                return False
    except urllib.error.URLError as e:
        print(f"[ERROR] Email MCP server not responding at {url}")
        print(f"  Error: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return False

if __name__ == '__main__':
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8707"
    success = verify_server(url)
    sys.exit(0 if success else 1)
