# 🔍 Python Basic Port Scanner

A lightweight command-line TCP port scanner built from scratch using Python's `socket` module — no Nmap, no Scapy, no external dependencies.

Built to understand the fundamentals of **TCP connect scanning**, **service enumeration**, and **banner grabbing** at the socket level.

---

## Features

- **TCP Connect Scan** — full three-way handshake to confirm open ports
- **Custom port ranges** — single port, comma-separated, or range (`1-1024`)
- **Banner grabbing** — pulls the first line of the service response on open ports
- **Multithreaded** — configurable worker threads for fast parallel scanning
- **Color-coded output** — open / closed / filtered at a glance
- **Zero dependencies** — pure Python 3 standard library only

---

## Requirements

- Python 3.10+
- No external packages needed

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/python-port-scanner.git
cd python-port-scanner
```

That's it. No `pip install` required.

---

## Usage

```bash
# Scan top common ports (default)
python scanner.py 192.168.1.1

# Scan a specific range
python scanner.py 192.168.1.1 -p 1-1024

# Scan specific ports
python scanner.py 192.168.1.1 -p 22,80,443,3306

# Enable banner grabbing
python scanner.py 192.168.1.1 -p 1-1024 -b

# Show closed/filtered ports too
python scanner.py 192.168.1.1 -p 1-1024 -v

# Adjust timeout and thread count
python scanner.py 192.168.1.1 -p 1-65535 -t 0.5 -w 200
```

---

## Options

| Flag | Long | Default | Description |
|------|------|---------|-------------|
| (positional) | `host` | — | Target IP or hostname |
| `-p` | `--ports` | top 22 | Port(s) to scan |
| `-t` | `--timeout` | `1.0` | Seconds per connection attempt |
| `-w` | `--workers` | `100` | Number of concurrent threads |
| `-b` | `--banners` | off | Grab service banners |
| `-v` | `--verbose` | off | Show closed/filtered ports |

---

## Example Output

```
────────────────────────────────────────────────────
  Target  : scanme.nmap.org  (45.33.32.156)
  Ports   : 22 port(s)
  Timeout : 1.0s   Threads: 100
  Banners : yes
  Started : 2026-05-10 14:32:01
────────────────────────────────────────────────────

  [+] 22     OPEN  SSH   SSH-2.0-OpenSSH_6.6.1p1
  [+] 80     OPEN  HTTP  Apache/2.4.7

────────────────────────────────────────────────────
  2 open port(s) found out of 22 scanned
  Finished : 2026-05-10 14:32:03
────────────────────────────────────────────────────
```

---

## How It Works

The scanner uses `socket.connect_ex()` for each port — it returns `0` if the connection succeeds (port open) and an error code otherwise. This avoids exception overhead for every closed port, keeping scans fast.

```python
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(timeout)
result = sock.connect_ex((host, port))  # 0 = open
```

Banner grabbing opens a second connection and reads the first 1024 bytes, returning the first line of the response (e.g. `SSH-2.0-OpenSSH_8.9p1`).

Threading is handled by `concurrent.futures.ThreadPoolExecutor`, scanning multiple ports in parallel.

---

## Legal Notice

> **Only scan systems you own or have explicit written permission to test.**
> Unauthorized port scanning may be illegal in your jurisdiction.
> This tool is intended for educational purposes and authorized security assessments only.

---

## Author

**OUSSAMA EL GOURJT** — [kimo](https://github.com/YOUR_USERNAME)
