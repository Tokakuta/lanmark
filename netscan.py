#!/usr/bin/env python3
"""netscan: discover live hosts with fping, then scan them with nmap."""
import argparse
import ipaddress
import subprocess
import sys


def discover(network):
    """Return the live hosts of a network, using fping."""
    # fping exits 1 when some hosts are unreachable: that is normal, not an error.
    result = subprocess.run(["fping", "-a", "-q", "-g", str(network)], capture_output=True, text=True)
    if result.returncode > 1:
        sys.exit(f"fping failed: {result.stderr.strip()}")
    return parse_fping(result.stdout)


def parse_fping(output):
    return sorted({line.strip() for line in output.splitlines() if line.strip()}, key=ipaddress.ip_address)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("network", type=ipaddress.ip_network, help="network to scan, e.g. 192.168.1.0/24")
    args = parser.parse_args()
    for host in discover(args.network):
        print(host)


if __name__ == "__main__":
    main()
