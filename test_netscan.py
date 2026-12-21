import argparse
import unittest

from netscan import ipv4_network, parse_fping, parse_nmap, report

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


class TestNetscan(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
