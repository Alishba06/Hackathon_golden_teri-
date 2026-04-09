#!/bin/bash
# Stop Email MCP Server

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
PID_FILE="$SKILL_DIR/.email-mcp.pid"

echo "Stopping Email MCP server..."

# Kill by PID file
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID"
        echo "Stopped process $PID"
    else
        echo "Process $PID not running"
    fi
    rm "$PID_FILE"
fi

# Also kill by process name
pkill -f "@modelcontextprotocol/server-gmail" 2>/dev/null || true
pkill -f "email-mcp" 2>/dev/null || true

echo "Email MCP server stopped"
