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


def parse_report(text):
    """Read back a netscan Markdown report: {ip: [(port, proto, service), ...]}."""
    ports = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4:
            continue
        try:
            ipaddress.ip_address(cells[0])
        except ValueError:
            continue  # header or separator row
        host = ports.setdefault(cells[0], [])
        if cells[1] != "-":
            host.append((int(cells[1]), cells[2], cells[3]))
    return ports


def previous_report(path):
    """argparse type: a netscan report to compare against."""
    try:
        with open(path) as f:
            ports = parse_report(f.read())
    except OSError as e:
        raise argparse.ArgumentTypeError(f"cannot read {path}: {e.strerror}")
    if not ports:
        raise argparse.ArgumentTypeError(f"{path} is not a netscan report")
    return ports


def diff(old, new):
    """Markdown lines describing what changed between two scans."""
    def key(ip):
        return ipaddress.ip_address(ip)

    def fmt(p):
        return f"{p[0]}/{p[1]} {p[2]}"

    lines = []
    for ip in sorted(new.keys() - old.keys(), key=key):
        open_ports = ", ".join(fmt(p) for p in new[ip]) or "no open port"
        lines.append(f"- **New host** {ip} ({open_ports})")
    for ip in sorted(old.keys() - new.keys(), key=key):
        lines.append(f"- Host gone: {ip}")
    for ip in sorted(old.keys() & new.keys(), key=key):
        before = {p[:2]: p for p in old[ip]}
        after = {p[:2]: p for p in new[ip]}
        for k in sorted(after.keys() - before.keys()):
            lines.append(f"- **New open port** {ip} {fmt(after[k])}")
        for k in sorted(before.keys() - after.keys()):
            lines.append(f"- Port closed: {ip} {fmt(before[k])}")
    return lines or ["- No change."]


def report(network, ports, previous=None):
    """Build a Markdown report from the scan results, with changes if a previous scan is given."""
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
    if previous is not None:
        lines += ["", "## Changes since previous scan", "", *diff(previous, ports)]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(prog="netscan", description=__doc__)
    parser.add_argument("network", type=ipv4_network, help="network to scan, e.g. 192.168.1.0/24")
    parser.add_argument("-o", "--output", help="write the report to this file instead of the terminal")
    parser.add_argument("-d", "--diff", metavar="REPORT", type=previous_report,
                        help="compare with a previous netscan report and list what changed")
    args = parser.parse_args()
    hosts = discover(args.network)
    if not hosts:
        sys.exit("No live host found.")
    markdown = report(args.network, scan(hosts), args.diff)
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
