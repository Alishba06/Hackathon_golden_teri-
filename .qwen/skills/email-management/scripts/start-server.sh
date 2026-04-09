#!/bin/bash
# Start Email MCP Server
# This script starts the email MCP server for Gmail integration

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"

echo "Starting Email MCP server..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Check if credentials exist
if [ ! -f "$SKILL_DIR/credentials.json" ]; then
    echo "Warning: credentials.json not found in $SKILL_DIR"
    echo "Please set up Gmail API credentials:"
    echo "1. Go to https://console.cloud.google.com/"
    echo "2. Enable Gmail API"
    echo "3. Create OAuth 2.0 credentials"
    echo "4. Download credentials.json to $SKILL_DIR"
    echo ""
fi

# Start the server (using a reference email MCP server)
# You can use any Gmail MCP server implementation
# Example: @modelcontextprotocol/server-gmail

cd "$SKILL_DIR"

# Check if server package exists, if not install
if [ ! -d "node_modules/@modelcontextprotocol" ]; then
    echo "Installing email MCP dependencies..."
    npm init -y > /dev/null 2>&1 || true
fi

# Start server on port 8707
echo "Starting server on port 8707..."
npx @modelcontextprotocol/server-gmail 2>&1 &
SERVER_PID=$!

echo $SERVER_PID > "$SKILL_DIR/.email-mcp.pid"
echo "Email MCP server started with PID: $SERVER_PID"
echo "Server running on port 8707"
echo ""
echo "To verify: python3 $SCRIPT_DIR/verify.py"
echo "To stop: bash $SCRIPT_DIR/stop-server.sh"
