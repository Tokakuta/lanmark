# netscan

[![tests](https://github.com/tokakuta/netscan/actions/workflows/tests.yml/badge.svg)](https://github.com/tokakuta/netscan/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Discover live hosts on a local network with `fping`, scan their most common ports with `nmap`, and get a clean Markdown report.

## How it works

1. **Discovery**: `fping` pings every address of the network and keeps the ones that answer.
2. **Port scan**: `nmap -T4 -F` scans the 100 most common ports of each live host (XML output, parsed in Python).
3. **Report**: results are rendered as a Markdown table, in the terminal or in a file.

No Python dependency: only the standard library.

## Requirements

- Python 3.11+
- `fping` and `nmap`

```bash
sudo apt install fping nmap
```

## Installation

```bash
git clone https://github.com/tokakuta/netscan.git
cd netscan
pipx install .        # or: pip install .
```

You can also run the script directly, without installing: `python3 netscan.py ...`

## Usage

```bash
netscan 192.168.1.0/24              # print the report
netscan 192.168.1.0/24 -o scan.md   # write it to a file
netscan 192.168.1.42/24             # host addresses are accepted: scans 192.168.1.0/24
```

## Limitations

- IPv4 only, up to a /16 network (65,536 addresses).
- Scans the 100 most common ports (`nmap -F`). Run with `sudo` for a more reliable SYN scan.

Example output:

```markdown
# Network scan: 192.168.1.0/24

- Date: 2026-12-21 17:53
- Live hosts: 2

| Host | Port | Protocol | Service |
|---|---|---|---|
| 192.168.1.1 | 53 | tcp | domain |
| 192.168.1.1 | 80 | tcp | http |
| 192.168.1.42 | - | - | no open port |
```

## Tests

```bash
python3 -m unittest -v
```

## Legal

Only scan networks you own or are explicitly allowed to test.
