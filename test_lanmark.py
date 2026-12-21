import argparse
import unittest

from lanmark import diff, ipv4_network, parse_fping, parse_nmap, parse_report, report

NMAP_XML = """<?xml version="1.0"?>
<nmaprun>
  <host>
    <address addr="192.168.1.10" addrtype="ipv4"/>
    <address addr="AA:BB:CC:DD:EE:FF" addrtype="mac"/>
    <ports>
      <port protocol="tcp" portid="22"><state state="open"/><service name="ssh"/></port>
      <port protocol="tcp" portid="80"><state state="closed"/><service name="http"/></port>
      <port protocol="tcp" portid="9999"><state state="open"/></port>
    </ports>
  </host>
  <host><address addr="192.168.1.2" addrtype="ipv4"/></host>
</nmaprun>"""


class TestLanmark(unittest.TestCase):
    def test_parse_fping_sorts_ips_numerically(self):
        self.assertEqual(parse_fping("192.168.1.10\n192.168.1.2\n\n"), ["192.168.1.2", "192.168.1.10"])

    def test_parse_nmap_keeps_only_open_ports(self):
        self.assertEqual(
            parse_nmap(NMAP_XML),
            {"192.168.1.10": [(22, "tcp", "ssh"), (9999, "tcp", "?")], "192.168.1.2": []},
        )

    def test_report_lists_hosts_without_open_ports(self):
        md = report("192.168.1.0/24", parse_nmap(NMAP_XML))
        self.assertIn("- Live hosts: 2", md)
        self.assertIn("| 192.168.1.10 | 22 | tcp | ssh |", md)
        self.assertIn("| 192.168.1.2 | - | - | no open port |", md)

    def test_ipv4_network_normalizes_host_address(self):
        self.assertEqual(str(ipv4_network("192.168.1.5/24")), "192.168.1.0/24")

    def test_ipv4_network_rejects_bad_input(self):
        for value in ("nope", "::1/128", "10.0.0.0/8"):
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                ipv4_network(value)

    def test_parse_report_round_trips(self):
        ports = parse_nmap(NMAP_XML)
        self.assertEqual(parse_report(report("192.168.1.0/24", ports)), ports)

    def test_parse_report_ignores_other_tables(self):
        self.assertEqual(parse_report("| a | b | c | d |\n|---|---|---|---|\n"), {})

    def test_diff_lists_every_kind_of_change(self):
        old = {"10.0.0.1": [(22, "tcp", "ssh"), (80, "tcp", "http")], "10.0.0.2": []}
        new = {"10.0.0.1": [(22, "tcp", "ssh"), (443, "tcp", "https")], "10.0.0.3": [(53, "udp", "domain")]}
        self.assertEqual(diff(old, new), [
            "- **New host** 10.0.0.3 (53/udp domain)",
            "- Host gone: 10.0.0.2",
            "- **New open port** 10.0.0.1 443/tcp https",
            "- Port closed: 10.0.0.1 80/tcp http",
        ])

    def test_diff_without_change(self):
        same = {"10.0.0.1": [(22, "tcp", "ssh")]}
        self.assertEqual(diff(same, same), ["- No change."])

    def test_report_appends_changes_only_with_previous(self):
        ports = parse_nmap(NMAP_XML)
        self.assertNotIn("## Changes", report("192.168.1.0/24", ports))
        self.assertIn("## Changes since previous scan", report("192.168.1.0/24", ports, ports))


if __name__ == "__main__":
    unittest.main()
