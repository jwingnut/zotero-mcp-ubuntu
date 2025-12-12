#!/bin/bash
export ZOTERO_BRIDGE_URL="http://192.168.56.1:5555"
exec /home/vboxuser/projects/zotero-mcp/.venv/bin/python \
     /home/vboxuser/projects/zotero-mcp/zotero_mcp.py
