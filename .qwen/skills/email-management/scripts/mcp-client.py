#!/usr/bin/env python3
"""
MCP Client for Email Management Skill
Communicates with Email MCP server via HTTP
"""

import argparse
import json
import urllib.request
import urllib.error
import sys
from pathlib import Path

DEFAULT_URL = "http://localhost:8707"

def call_tool(url: str, tool: str, params: dict) -> dict:
    """Call an MCP tool via HTTP"""
    endpoint = f"{url}/tools/call"
    payload = {
        "name": tool,
        "arguments": params
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result
    except urllib.error.URLError as e:
        print(f"Error connecting to MCP server: {e}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description='Email MCP Client')
    parser.add_argument('-u', '--url', default=DEFAULT_URL,
                       help=f'MCP server URL (default: {DEFAULT_URL})')
    parser.add_argument('-t', '--tool', required=True,
                       help='Tool name to call')
    parser.add_argument('-p', '--params', required=True,
                       help='JSON parameters')
    
    args = parser.parse_args()
    
    try:
        params = json.loads(args.params)
    except json.JSONDecodeError as e:
        print(f"Invalid JSON in params: {e}", file=sys.stderr)
        sys.exit(1)
    
    result = call_tool(args.url, args.tool, params)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
