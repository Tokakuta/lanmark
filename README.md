<p align="center">
  <img src="assets/banner.jpg" alt="netscan banner: map your local network in one command" width="900">
</p>

<p align="center">
  <a href="https://github.com/tokakuta/netscan/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/tokakuta/netscan/tests.yml?branch=main&label=tests&style=for-the-badge&color=00e5ff"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-00e5ff?style=for-the-badge&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-00e5ff?style=for-the-badge"></a>
</p>

# netscan

[Version française](README.fr.md)

netscan finds the live hosts on an IPv4 network with `fping`, scans their 100 most common ports with `nmap`, and prints the result as a Markdown table. It is a single Python file with no dependencies outside the standard library.

```bash
netscan 192.168.1.0/24 -o scan.md
```

<p align="center">
  <img src="assets/demo.svg" alt="Real netscan output on 127.0.0.0/29: six live hosts, two with an open port" width="900">
</p>

## How it works

![Pipeline: a network range goes into fping, live hosts go into nmap, open ports become a Markdown report](assets/pipeline.svg)

1. `fping -a -g` pings every address in the range and keeps the ones that answer.
2. `nmap -T4 -F -oX -` scans those hosts. netscan reads its XML output with `xml.etree`.
3. The hosts are sorted by address and written as a Markdown table. Hosts with no open port get a row too, so you can see they answered.

If `fping` or `nmap` is missing, netscan stops and prints the `apt install` command for it.

## Quick start

```bash
- 1. External tools (Debian / Ubuntu / Raspberry Pi OS)
sudo apt install fping nmap

- 2. netscan
git clone https://github.com/tokakuta/netscan.git
cd netscan
pipx install .        # or: pip install .

- 3. Scan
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

## Comparing two scans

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

The tests cover the fping and nmap parsers, the report, `--diff` and the input checks. [GitHub Actions](.github/workflows/tests.yml) runs them on Python 3.11 to 3.15 for every pull request.

## Legal

> [!CAUTION]
> Only scan networks you own, or with written permission. Unauthorised scanning can be a crime: the Computer Misuse Act in the UK, the CFAA in the US, article 323-1 of the Code pénal in France.

## Why I Wrote Netscan 

1. Learn
   - I wrote netscan to understand how host discovery and port scanning work. nmap and ndiff already do all of this; building a small version myself taught me how fping and nmap report their results, and how to drive system tools from Python and parse their XML output.

2. Obsidian
    - I keep my notes in Obsidian, and I wanted my network scans there too. nmap's output is hard to read in a note, so netscan writes a Markdown table I can drop straight into my vault and compare over time.

3. Monitoring My Network
    -  I run netscan every night with cron on my home network. With --diff, the report starts with what changed since the previous night, so a new device or a newly opened port shows up without reading the whole table.

## License

[MIT](LICENSE) © Tokakuta. Security issues: see [SECURITY.md](SECURITY.md).
