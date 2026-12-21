#!/usr/bin/env python3
"""netscan: discover live hosts with fping, then scan them with nmap."""
import argparse
import ipaddress
import subprocess
import sys
import xml.etree.ElementTree as ET


def discover(network):
    """Return the live hosts of a network, using fping."""
    # fping exits 1 when some hosts are unreachable: that is normal, not an error.
    result = subprocess.run(["fping", "-a", "-q", "-g", str(network)], capture_output=True, text=True)
    if result.returncode > 1:
        sys.exit(f"fping failed: {result.stderr.strip()}")
    return parse_fping(result.stdout)


def parse_fping(output):
    return sorted({line.strip() for line in output.splitlines() if line.strip()}, key=ipaddress.ip_address)


def scan(hosts):
    """Scan the 100 most common ports of each host; return {ip: [(port, proto, service), ...]}."""
    result = subprocess.run(["nmap", "-T4", "-F", "-oX", "-", *hosts], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"nmap failed: {result.stderr.strip()}")
    return parse_nmap(result.stdout)


def parse_nmap(xml):
    ports = {}
    for host in ET.fromstring(xml).iter("host"):
        ip = host.find("address[@addrtype='ipv4']").get("addr")
        ports[ip] = [
            (int(p.get("portid")), p.get("protocol"), p.find("service").get("name") if p.find("service") is not None else "?")
            for p in host.iter("port")
            if p.find("state").get("state") == "open"
        ]
    return ports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("network", type=ipaddress.ip_network, help="network to scan, e.g. 192.168.1.0/24")
    args = parser.parse_args()
    hosts = discover(args.network)
    if not hosts:
        sys.exit("No live host found.")
    for ip, ports in scan(hosts).items():
        print(ip, ports)


if __name__ == "__main__":
    main()
