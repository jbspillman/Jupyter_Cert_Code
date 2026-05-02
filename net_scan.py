"""
net_scan.py — Multi-threaded network scanner
Supports: single IPs, hostnames, CIDR subnets, or mixed input files
"""

import platform
import socket
import subprocess
import ipaddress
import argparse
import sys
import csv
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path


# ──────────────────────────────────────────────
# Result dataclass
# ──────────────────────────────────────────────

@dataclass
class ScanResult:
    target:         str
    target_type:    str
    ping_ok:        bool        = False
    fwd_ok:         bool        = False
    fwd_ip:         str | None  = None
    rev_ok:         bool        = False
    rev_hostname:   str | None  = None
    rev_ips:        list[str]   = field(default_factory=list)
    dns_consistent: bool | None = None   # None = could not be checked
    dns_note:       str | None  = None   # describes what mismatched
    error:          str | None  = None

    def status_line(self) -> str:
        ping = "✓ PING" if self.ping_ok else "✗ PING"
        fwd  = f"✓ FWD({self.fwd_ip})"          if self.fwd_ok  else "✗ FWD"
        rev  = f"✓ REV({self.rev_hostname})"     if self.rev_ok  else "✗ REV"

        if self.dns_consistent is True:
            dns = "✓ CONSISTENT"
        elif self.dns_consistent is False:
            dns = f"✗ MISMATCH  [{self.dns_note}]"
        else:
            dns = f"? DNS N/A   [{self.dns_note or ''}]"

        return f"  {self.target:<40}  {ping:<8}  {fwd:<28}  {rev:<32}  {dns}"


# ──────────────────────────────────────────────
# Core probe functions
# ──────────────────────────────────────────────

def check_ping(host: str, timeout: int = 2, count: int = 1) -> bool:
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
    else:
        cmd = ["ping", "-c", str(count), "-W", str(timeout), host]
    try:
        return subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout + 1
        ).returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def check_dns_name(host: str) -> tuple[bool, str | None]:
    """Forward lookup: hostname → IP."""
    if not host or not isinstance(host, str):
        return False, None
    host = host.strip()
    try:
        ip = socket.gethostbyname(host)
        return True, ip
    except (socket.gaierror, Exception):
        return False, None


def check_dns_ip(ip: str) -> tuple[bool, str | None, list[str]]:
    """Reverse lookup: IP → hostname + associated IPs."""
    if not ip or not isinstance(ip, str):
        return False, None, []
    ip = ip.strip()
    try:
        socket.inet_aton(ip)
    except OSError:
        try:
            socket.inet_pton(socket.AF_INET6, ip)
        except OSError:
            return False, None, []
    try:
        hostname, _, ip_addresses = socket.gethostbyaddr(ip)
        return True, hostname, list(ip_addresses)
    except (socket.herror, socket.gaierror, Exception):
        return False, None, []


# ──────────────────────────────────────────────
# Unified scan worker
# ──────────────────────────────────────────────

def scan_target(target: str, ping_timeout: int = 2) -> ScanResult:
    target = target.strip()

    try:
        ipaddress.ip_address(target)
        target_type = "ip"
    except ValueError:
        target_type = "hostname"

    result = ScanResult(target=target, target_type=target_type)

    try:
        result.ping_ok = check_ping(target, timeout=ping_timeout)

        if target_type == "hostname":
            # Forward: hostname → IP
            result.fwd_ok, result.fwd_ip = check_dns_name(target)

            if result.fwd_ok and result.fwd_ip:
                # Reverse: resolved IP → hostname
                result.rev_ok, result.rev_hostname, result.rev_ips = check_dns_ip(result.fwd_ip)

                # Validate: does the reverse hostname match the original input?
                if result.rev_ok and result.rev_hostname:
                    if result.rev_hostname.lower().rstrip(".") == target.lower().rstrip("."):
                        result.dns_consistent = True
                    else:
                        result.dns_consistent = False
                        result.dns_note = f"REV returned '{result.rev_hostname}' expected '{target}'"
                else:
                    result.dns_consistent = None
                    result.dns_note = "reverse lookup failed on resolved IP"

        else:  # target_type == "ip"
            # Reverse: IP → hostname
            result.rev_ok, result.rev_hostname, result.rev_ips = check_dns_ip(target)

            if result.rev_ok and result.rev_hostname:
                # Forward: resolved hostname → IP
                result.fwd_ok, result.fwd_ip = check_dns_name(result.rev_hostname)

                # Validate: does the forward IP match the original input?
                if result.fwd_ok and result.fwd_ip:
                    if result.fwd_ip == target:
                        result.dns_consistent = True
                    else:
                        result.dns_consistent = False
                        result.dns_note = f"FWD returned '{result.fwd_ip}' expected '{target}'"
                else:
                    result.dns_consistent = None
                    result.dns_note = "forward lookup failed on resolved hostname"
            else:
                result.dns_consistent = None
                result.dns_note = "no PTR record found"

    except Exception as e:
        result.error = str(e)

    return result


# ──────────────────────────────────────────────
# Input parsing
# ──────────────────────────────────────────────

def parse_targets(targets_raw: list[str]) -> list[str]:
    """
    Expand a mixed list of IPs, hostnames, and CIDR subnets into
    a flat deduplicated list of scannable targets.
    """
    expanded: list[str] = []
    seen: set[str] = set()

    for entry in targets_raw:
        entry = entry.strip()
        if not entry or entry.startswith("#"):
            continue

        # Try CIDR subnet
        try:
            network = ipaddress.ip_network(entry, strict=False)
            # Skip /32 — treat as single IP, not a "subnet scan"
            if network.prefixlen < 32:
                for host in network.hosts():
                    h = str(host)
                    if h not in seen:
                        seen.add(h)
                        expanded.append(h)
                continue
        except ValueError:
            pass

        # Plain IP or hostname
        if entry not in seen:
            seen.add(entry)
            expanded.append(entry)

    return expanded


def load_target_file(path: str) -> list[str]:
    """Read targets from a file — one entry per line, # for comments."""
    targets = []
    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                targets.append(line)
    return targets


# ──────────────────────────────────────────────
# Output writers
# ──────────────────────────────────────────────

def print_results(results: list[ScanResult], show_all: bool = True) -> None:
    reachable = [r for r in results if r.ping_ok]
    unreachable = [r for r in results if not r.ping_ok]

    print(f"\n{'═'*80}")
    print(f"  SCAN COMPLETE  —  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Total: {len(results)}  |  Reachable: {len(reachable)}  |  Unreachable: {len(unreachable)}")
    print(f"{'═'*80}")

    if reachable:
        print(f"\n  ── REACHABLE ({len(reachable)}) ──")
        for r in reachable:
            print(r.status_line())

    if unreachable and show_all:
        print(f"\n  ── UNREACHABLE ({len(unreachable)}) ──")
        for r in unreachable:
            print(r.status_line())

    print()


def write_csv(results: list[ScanResult], path: str) -> None:
    fields = ["target", "target_type", "ping_ok", "fwd_ok", "fwd_ip",
              "rev_ok", "rev_hostname", "rev_ips", "error"]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in results:
            row = asdict(r)
            row["rev_ips"] = ",".join(row["rev_ips"])
            writer.writerow(row)
    print(f"  CSV saved → {path}")


def write_json(results: list[ScanResult], path: str) -> None:
    with open(path, "w") as f:
        json.dump([asdict(r) for r in results], f, indent=2)
    print(f"  JSON saved → {path}")


# ──────────────────────────────────────────────
# Scanner orchestrator
# ──────────────────────────────────────────────

def run_scan(
    targets:      list[str],
    threads:      int  = 50,
    ping_timeout: int  = 2,
    show_all:     bool = True,
    head:         int | None = None,
    tail:         int | None = None,    
    output_csv:   str | None = None,
    output_json:  str | None = None,
) -> list[ScanResult]:

    expanded = parse_targets(targets)
    
    if head:
        expanded = expanded[:head]
    elif tail:
        expanded = expanded[-tail:]

    if not expanded:
        print("No valid targets found.")
        return []

    print(f"\n  Scanning {len(expanded)} targets using {threads} threads...")

    results: list[ScanResult] = []

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {
            executor.submit(scan_target, t, ping_timeout): t
            for t in expanded
        }
        completed = 0
        for future in as_completed(futures):
            completed += 1
            result = future.result()
            results.append(result)
            # Live progress indicator
            icon = "✓" if result.ping_ok else "✗"
            print(f"  [{completed:>4}/{len(expanded)}] {icon} {result.target}", end="\r")

    # Sort: reachable first, then alphabetically
    results.sort(key=lambda r: (not r.ping_ok, r.target))

    print_results(results, show_all=show_all)

    if output_csv:
        write_csv(results, output_csv)
    if output_json:
        write_json(results, output_json)

    return results


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="net_scan.py",
        description="Multi-threaded ping + DNS forward/reverse scanner",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
examples:
  # Scan a single IP
  python net_scan.py -t 10.0.0.1

  # Scan a hostname
  python net_scan.py -t mint01.lab.home.net

  # Scan a subnet
  python net_scan.py -s 10.0.0.0/25

  # Scan multiple subnets + IPs
  python net_scan.py -s 10.0.0.0/25 192.168.1.0/24 -t 8.8.8.8

  # Read targets from a file (IPs, hostnames, CIDRs, one per line)
  python net_scan.py -f targets.txt

  # Mix file + direct targets, export results
  python net_scan.py -f targets.txt -t 10.0.0.5 --csv results.csv --json results.json

  # Only show reachable hosts
  python net_scan.py -s 10.0.0.0/25 --reachable-only
"""
    )
    p.add_argument("-t", "--targets",      nargs="+", metavar="TARGET",
                   help="One or more IPs or hostnames")
    p.add_argument("-s", "--subnets",      nargs="+", metavar="CIDR",
                   help="One or more CIDR subnets to scan (e.g. 10.0.0.0/25)")
    p.add_argument("-f", "--file",         metavar="FILE",
                   help="File with targets (IPs, hostnames, CIDRs), one per line")
    p.add_argument("--threads",            type=int, default=50, metavar="N",
                   help="Thread pool size (default: 50)")
    p.add_argument("--timeout",            type=int, default=2,  metavar="SEC",
                   help="Ping timeout in seconds (default: 2)")
    p.add_argument("--reachable-only",     action="store_true",
                   help="Only print reachable hosts in output")
    p.add_argument("--csv",                metavar="FILE",
                   help="Export results to CSV")
    p.add_argument("--json",               metavar="FILE",
                   help="Export results to JSON")
    p.add_argument("--head", type=int, metavar="N",
                help="Only scan the first N targets")
    p.add_argument("--tail", type=int, metavar="N",
                help="Only scan the last N targets")                   
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    raw_targets: list[str] = []

    if args.targets:
        raw_targets.extend(args.targets)
    if args.subnets:
        raw_targets.extend(args.subnets)
    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        raw_targets.extend(load_target_file(args.file))

    if not raw_targets:
        parser.print_help()
        sys.exit(1)

    if args.head and args.tail:
        print("Error: --head and --tail are mutually exclusive.", file=sys.stderr)
        sys.exit(1)

    run_scan(
        targets      = raw_targets,
        threads      = args.threads,
        ping_timeout = args.timeout,
        show_all     = not args.reachable_only,
        head         = args.head,
        tail         = args.tail,
        output_csv   = args.csv,
        output_json  = args.json,
    )


if __name__ == "__main__":
    main()
