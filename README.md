<p align="center">
  <img src="assets/banner.jpg" alt="netscan banner: map your local network in one command" width="900">
</p>

<p align="center">
  <a href="https://github.com/tokakuta/netscan/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/tokakuta/netscan/tests.yml?branch=main&label=tests&style=for-the-badge&color=00e5ff"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-00e5ff?style=for-the-badge&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-00e5ff?style=for-the-badge"></a>
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-ff2bd6?style=for-the-badge">
  <img alt="Platform: Linux" src="https://img.shields.io/badge/platform-Linux-0b0f1a?style=for-the-badge&logo=linux&logoColor=white">
</p>

# netscan

[Version française](README.fr.md)

**netscan** maps a local network in one command. It finds the live hosts with `fping`, scans their most common ports with `nmap`, and writes the result as a clean Markdown report, ready to paste into notes, an issue or an audit.

```bash
netscan 192.168.1.0/24 -o scan.md
```

<p align="center">
  <img src="assets/demo.svg" alt="Real netscan output on 127.0.0.0/29: six live hosts, two with an open port" width="900">
</p>

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Watch your network](#watch-your-network)
- [Limitations](#limitations)
- [Development](#development)
- [Repository layout](#repository-layout)
- [Legal](#legal)
- [License](#license)

## Features

| | |
|---|---|
| **Fast discovery** | `fping` pings the whole range in one pass and keeps only the hosts that answer. |
| **Port scan** | `nmap -T4 -F` scans the 100 most common ports of each live host. |
| **Markdown report** | One table: host, port, protocol, service. Printed or written to a file. |
| **Safe input** | IPv4 only, `/16` max, host addresses like `192.168.1.42/24` are normalised. |
| **Change detection** | `--diff` compares with a previous report: new hosts, hosts gone, new and closed ports. |
| **Clear errors** | Missing tool? netscan tells you the exact install command. |
| **Zero dependencies** | Python standard library only. Tested on Python 3.11 to 3.15. |

## How it works

![Pipeline: a network range goes into fping, live hosts go into nmap, open ports become a Markdown report](assets/pipeline.svg)

1. **Discovery**: `fping -a -g` pings every address of the range.
2. **Port scan**: `nmap -T4 -F -oX -` scans the live hosts; its XML output is parsed with `xml.etree`.
3. **Report**: hosts are sorted numerically and rendered as a Markdown table. Hosts with no open port are listed too.

## Quick start

```bash
# 1. External tools (Debian / Ubuntu / Raspberry Pi OS)
sudo apt install fping nmap

# 2. netscan
git clone https://github.com/tokakuta/netscan.git
cd netscan
pipx install .        # or: pip install .

# 3. Scan
netscan 192.168.1.0/24
```

> [!TIP]
> No install needed to try it: `python3 netscan.py 192.168.1.0/24` works straight from the clone.

## Usage

```text
usage: netscan [-h] [-o OUTPUT] [-d REPORT] network
```

| Command | Result |
|---|---|
| `netscan 192.168.1.0/24` | Prints the report in the terminal |
| `netscan 192.168.1.0/24 -o scan.md` | Writes the report to `scan.md` |
| `netscan 192.168.1.0/24 --diff scan.md` | Adds the changes since `scan.md` to the report |
| `netscan 192.168.1.42/24` | Host address accepted: scans `192.168.1.0/24` |
| `sudo "$(command -v netscan)" 192.168.1.0/24` | Root: nmap uses a faster, more reliable SYN scan (sudo does not see `~/.local/bin`) |

Not sure of your range? `ip -4 addr` shows it (e.g. `inet 192.168.1.42/24`).

## Watch your network

`--diff` reads a previous report and appends what changed:

```markdown
## Changes since previous scan

- **New host** 192.168.1.57 (22/tcp ssh)
- Host gone: 192.168.1.12
- **New open port** 192.168.1.1 443/tcp https
- Port closed: 192.168.1.1 80/tcp http
```

Use the same file for `--diff` and `-o`: the previous report is read before the scan, then replaced. Run it every night with cron to spot unknown devices:

```cron
0 3 * * * $HOME/.local/bin/netscan 192.168.1.0/24 --diff ~/scan.md -o ~/scan.md
```

> [!NOTE]
> The first run needs a starting point: run `netscan 192.168.1.0/24 -o ~/scan.md` once.

## Limitations

- IPv4 only, up to a `/16` network (65,536 addresses).
- Top 100 ports only (`nmap -F`): a service on an unusual port will not show up.
- Hosts that block ping (ICMP) are not detected by `fping`, so they are not scanned.

## Development

```bash
python3 -m unittest -v
```

Tests cover the fping and nmap parsers, the report and the input validation. They run on every push and pull request through [GitHub Actions](.github/workflows/tests.yml), and [Dependabot](.github/dependabot.yml) keeps the actions up to date.

## Repository layout

```text
netscan/
├── netscan.py           # the whole tool: discovery, scan, report, CLI
├── test_netscan.py      # unit tests
├── pyproject.toml       # packaging: installs the `netscan` command
├── assets/              # banner, pipeline diagram, output capture, social preview
├── .github/
│   ├── workflows/tests.yml
│   └── dependabot.yml
├── README.md, README.fr.md
├── SECURITY.md          # how to report a vulnerability
└── LICENSE              # MIT
```

## Legal

> [!CAUTION]
> Only scan networks you own, or with written permission. Unauthorised scanning can be a crime: the Computer Misuse Act in the UK, the CFAA in the US, article 323-1 of the Code pénal in France.

## License

[MIT](LICENSE) © Tokakuta. Security issues: see [SECURITY.md](SECURITY.md).
