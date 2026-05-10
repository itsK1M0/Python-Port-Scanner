#!/usr/bin/env python3
"""
Basic Port Scanner
Author: OUSSAMA EL GOURJT (kimo)
"""

import socket
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# ── ANSI Colors ────────────────────────────────────────────────────────────────
GREEN  = '\033[92m'
RED    = '\033[91m'
YELLOW = '\033[93m'
CYAN   = '\033[96m'
RESET  = '\033[0m'
BOLD   = '\033[1m'

# ── Common ports + service names ───────────────────────────────────────────────
COMMON_PORTS = [
    21, 22, 23, 25, 53, 80, 110, 111, 135, 139,
    143, 443, 445, 993, 995, 1723, 3306, 3389,
    5900, 8080, 8443, 8888
]

SERVICE_NAMES = {
    21:   'FTP',
    22:   'SSH',
    23:   'Telnet',
    25:   'SMTP',
    53:   'DNS',
    80:   'HTTP',
    110:  'POP3',
    111:  'RPC',
    135:  'MSRPC',
    139:  'NetBIOS',
    143:  'IMAP',
    443:  'HTTPS',
    445:  'SMB',
    993:  'IMAPS',
    995:  'POP3S',
    1723: 'PPTP',
    3306: 'MySQL',
    3389: 'RDP',
    5900: 'VNC',
    8080: 'HTTP-Alt',
    8443: 'HTTPS-Alt',
    8888: 'HTTP-Dev',
}


# ── Core functions ─────────────────────────────────────────────────────────────

def resolve_host(host: str) -> str:
    """Resolve hostname to IP address."""
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        print(f"{RED}[!] Could not resolve host: {host}{RESET}")
        sys.exit(1)


def grab_banner(host: str, port: int, timeout: float) -> str:
    """Attempt to grab service banner from an open port."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        # Send a generic HTTP request to provoke a response on web ports
        if port in (80, 8080, 8888):
            sock.send(b'HEAD / HTTP/1.0\r\n\r\n')
        banner = sock.recv(1024).decode(errors='ignore').strip()
        sock.close()
        # Return only the first line of the banner
        return banner.splitlines()[0] if banner else ''
    except Exception:
        return ''


def scan_port(host: str, port: int, timeout: float, banners: bool) -> dict:
    """
    Attempt a TCP connect to host:port.
    Returns a dict with port, state, service, and banner.
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()

        if result == 0:
            service = SERVICE_NAMES.get(port, '')
            banner  = grab_banner(host, port, timeout) if banners else ''
            return {'port': port, 'state': 'open', 'service': service, 'banner': banner}
        else:
            return {'port': port, 'state': 'closed', 'service': '', 'banner': ''}

    except socket.error:
        return {'port': port, 'state': 'filtered', 'service': '', 'banner': ''}


def parse_ports(port_arg: str) -> list[int]:
    """
    Parse port argument into a list of ints.
    Accepts: '80', '22,80,443', '1-1024'
    """
    ports = []
    for part in port_arg.split(','):
        part = part.strip()
        if '-' in part:
            start, end = part.split('-', 1)
            ports.extend(range(int(start), int(end) + 1))
        else:
            ports.append(int(part))
    return sorted(set(ports))


def print_result(r: dict, show_closed: bool) -> None:
    """Print a single port result with color."""
    if r['state'] == 'open':
        service = f"  {CYAN}{r['service']}{RESET}" if r['service'] else ''
        banner  = f"  {YELLOW}{r['banner']}{RESET}"  if r['banner']  else ''
        print(f"  {GREEN}[+]{RESET} {BOLD}{r['port']:<6}{RESET} OPEN{service}{banner}")
    elif r['state'] == 'filtered':
        if show_closed:
            print(f"  {YELLOW}[?]{RESET} {r['port']:<6} FILTERED")
    else:
        if show_closed:
            print(f"  {RED}[-]{RESET} {r['port']:<6} CLOSED")


# ── CLI ────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog='scanner',
        description='Basic Python port scanner — TCP connect + banner grabbing',
        formatter_class=argparse.RawTextHelpFormatter,
    )
    p.add_argument('host',           help='Target host (IP or hostname)')
    p.add_argument('-p', '--ports',  help='Ports: "80", "22,80,443", "1-1024"\n(default: top 22 common ports)', default=None)
    p.add_argument('-t', '--timeout',help='Timeout per port in seconds (default: 1.0)', type=float, default=1.0)
    p.add_argument('-w', '--workers',help='Concurrent threads (default: 100)',           type=int,   default=100)
    p.add_argument('-b', '--banners',help='Attempt banner grabbing on open ports',        action='store_true')
    p.add_argument('-v', '--verbose',help='Show closed and filtered ports',               action='store_true')
    return p


def main() -> None:
    parser = build_parser()
    args   = parser.parse_args()

    ip    = resolve_host(args.host)
    ports = parse_ports(args.ports) if args.ports else COMMON_PORTS

    print(f"\n{BOLD}{'─'*52}{RESET}")
    print(f"  {BOLD}Target  :{RESET} {args.host}  ({ip})")
    print(f"  {BOLD}Ports   :{RESET} {len(ports)} port(s)")
    print(f"  {BOLD}Timeout :{RESET} {args.timeout}s   {BOLD}Threads:{RESET} {args.workers}")
    print(f"  {BOLD}Banners :{RESET} {'yes' if args.banners else 'no'}")
    print(f"  {BOLD}Started :{RESET} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{BOLD}{'─'*52}{RESET}\n")

    open_ports = []
    results    = []

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(scan_port, ip, port, args.timeout, args.banners): port
            for port in ports
        }
        for future in as_completed(futures):
            r = future.result()
            results.append(r)
            if r['state'] == 'open':
                open_ports.append(r)

    # Print sorted results
    for r in sorted(results, key=lambda x: x['port']):
        print_result(r, args.verbose)

    print(f"\n{BOLD}{'─'*52}{RESET}")
    print(f"  {GREEN}{len(open_ports)} open port(s){RESET} found out of {len(ports)} scanned")
    print(f"  Finished : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{BOLD}{'─'*52}{RESET}\n")


if __name__ == '__main__':
    main()
