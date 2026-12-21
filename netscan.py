#!/usr/bin/env python3
"""netscan: discover live hosts with fping, then scan them with nmap."""
import argparse
import datetime
import ipaddress
import subprocess
import sys
import xml.etree.ElementTree as ET

MAX_ADDRESSES = 65536  # a /16: bigger networks take hours to scan, usually a typo


def ipv4_network(value):
    """argparse type: an IPv4 network small enough to scan, e.g. 192.168.1.0/24."""
    try:
        network = ipaddress.ip_network(value, strict=False)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid network: {value!r} (expected e.g. 192.168.1.0/24)")
    if network.version != 4:
        raise argparse.ArgumentTypeError("only IPv4 networks are supported")
    if network.num_addresses > MAX_ADDRESSES:
        raise argparse.ArgumentTypeError(f"{network} is too large (max /16)")
    return network


def run(cmd):
    """Run an external tool, with a clear message if it is not installed."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit(f"{cmd[0]} is not installed. On Debian/Ubuntu: sudo apt install {cmd[0]}")


def discover(network):
    """Return the live hosts of a network, using fping."""
    # fping exits 1 when some hosts are unreachable: that is normal, not an error.
    result = run(["fping", "-a", "-q", "-g", str(network)])
    if result.returncode > 1:
        sys.exit(f"fping failed: {result.stderr.strip()}")
    return parse_fping(result.stdout)


def parse_fping(output):
    return sorted({line.strip() for line in output.splitlines() if line.strip()}, key=ipaddress.ip_address)


def scan(hosts):
    """Scan the 100 most common ports of each host; return {ip: [(port, proto, service), ...]}."""
    result = run(["nmap", "-T4", "-F", "-oX", "-", *hosts])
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


def report(network, ports):
    """Build a Markdown report from the scan results."""
    lines = [
        f"# Network scan: {network}",
        "",
        f"- Date: {datetime.datetime.now():%Y-%m-%d %H:%M}",
        f"- Live hosts: {len(ports)}",
        "",
        "| Host | Port | Protocol | Service |",
        "|---|---|---|---|",
    ]
    for ip in sorted(ports, key=ipaddress.ip_address):
        for port, proto, service in ports[ip] or [("-", "-", "no open port")]:
            lines.append(f"| {ip} | {port} | {proto} | {service} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(prog="netscan", description=__doc__)
    parser.add_argument("network", type=ipv4_network, help="network to scan, e.g. 192.168.1.0/24")
    parser.add_argument("-o", "--output", help="write the report to this file instead of the terminal")
    args = parser.parse_args()
    hosts = discover(args.network)
    if not hosts:
        sys.exit("No live host found.")
    markdown = report(args.network, scan(hosts))
    if args.output:
        with open(args.output, "w") as f:
            f.write(markdown)
        print(f"Report written to {args.output}")
    else:
        print(markdown, end="")


def cli():
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nScan interrupted.")


if __name__ == "__main__":
    cli()
