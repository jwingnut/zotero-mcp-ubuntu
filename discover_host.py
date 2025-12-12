#!/usr/bin/env python3
# discover_host.py
import subprocess
import socket
import urllib.request
import json

def get_default_gateway():
    """Get the default gateway IP"""
    try:
        result = subprocess.run(['ip', 'route'], capture_output=True, text=True)
        for line in result.stdout.split('\n'):
            if 'default' in line:
                parts = line.split()
                if 'via' in parts:
                    return parts[parts.index('via') + 1]
    except:
        pass
    return None

def get_all_routes():
    """Get all network routes"""
    routes = []
    try:
        result = subprocess.run(['ip', 'route'], capture_output=True, text=True)
        for line in result.stdout.split('\n'):
            if line.strip():
                routes.append(line.strip())
    except:
        pass
    return routes

def test_bridge_connection(ip, port=5555, timeout=3):
    """Test if the Zotero bridge is reachable at this IP"""
    url = f"http://{ip}:{port}/health"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode())
            return True, data
    except Exception as e:
        return False, str(e)

def scan_common_hosts(port=5555):
    """Scan common VirtualBox host IPs"""
    common_ips = [
        get_default_gateway(),  # NAT gateway
        '10.0.2.2',             # Default NAT
        '192.168.56.1',         # Default Host-Only
        '192.168.1.1',          # Common router
    ]

    # Remove None and duplicates
    common_ips = list(set(ip for ip in common_ips if ip))

    results = []
    for ip in common_ips:
        success, data = test_bridge_connection(ip, port)
        results.append({
            'ip': ip,
            'port': port,
            'url': f"http://{ip}:{port}",
            'reachable': success,
            'response': data if success else None
        })

    return results

if __name__ == '__main__':
    print("=" * 60)
    print("Zotero Bridge Host Discovery")
    print("=" * 60)

    print("\n[Network Routes]")
    routes = get_all_routes()
    for route in routes:
        print(f"  {route}")

    print("\n[Default Gateway]")
    gateway = get_default_gateway()
    print(f"  {gateway or 'Not found'}")

    print("\n[Scanning for Zotero Bridge...]")
    print("  (Make sure the bridge is running on Windows)")

    results = scan_common_hosts()

    found = False
    for r in results:
        status = "✓ FOUND" if r['reachable'] else "✗ Not reachable"
        print(f"  {r['url']}: {status}")
        if r['reachable']:
            found = True
            print(f"    Response: {r['response']}")

    print("\n[Result]")
    if found:
        working = [r for r in results if r['reachable']][0]
        print(f"  Bridge URL: {working['url']}")
        print(f"\n  Set this environment variable:")
        print(f"    export ZOTERO_BRIDGE_URL=\"{working['url']}\"")
    else:
        print("  Bridge not found automatically.")
        print("  Please provide the Windows host IP manually.")
        print("  Run on Windows: python configure.py")

    print("=" * 60)
