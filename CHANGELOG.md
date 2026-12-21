# Changelog

## 0.2.0 (2026-12-21)

- Renamed from netscan to lanmark: the netscan name is already used on PyPI and by SoftPerfect Network Scanner. The command is now `lanmark`.
- `--diff REPORT` compares the scan with a previous lanmark report and lists new hosts, hosts gone, new open ports and closed ports.

## 0.1.0 (2026-12-21)

First release.

- Host discovery with `fping`, scan of the 100 most common ports with `nmap`, Markdown report printed or written with `-o`.
- Rejects IPv6 and networks larger than a `/16`; accepts host addresses such as `192.168.1.42/24`.
- Prints the install command when `fping` or `nmap` is missing.
- Installable with `pipx install .`; tested on Python 3.11 to 3.15.
