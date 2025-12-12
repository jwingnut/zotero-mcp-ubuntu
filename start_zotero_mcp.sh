#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check for bridge URL
if [ -z "$ZOTERO_BRIDGE_URL" ]; then
    echo "ERROR: ZOTERO_BRIDGE_URL not set!"
    echo ""
    echo "Run discovery first:"
    echo "  python3 discover_host.py"
    echo ""
    echo "Then set the URL:"
    echo '  export ZOTERO_BRIDGE_URL="http://<HOST_IP>:5555"'
    echo ""
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

echo "============================================================"
echo "Zotero MCP Server"
echo "============================================================"
echo "Bridge URL: $ZOTERO_BRIDGE_URL"
echo "============================================================"

# Test connection first
echo "Testing connection to bridge..."
if curl -s --connect-timeout 5 "$ZOTERO_BRIDGE_URL/health" > /dev/null 2>&1; then
    echo "✓ Bridge is reachable"
else
    echo "✗ Cannot reach bridge at $ZOTERO_BRIDGE_URL"
    echo "  Make sure the bridge is running on Windows"
    exit 1
fi

echo ""
echo "Starting MCP server..."
python zotero_mcp.py
