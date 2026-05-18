#!/usr/bin/env python3
"""
ProxyFlow v2.0 - Enhanced Async Proxy Checker
by S3RGI09
"""

import asyncio
import aiohttp
import random
import time
import os
import sys
import json
import csv
import argparse
import signal
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional
from collections import defaultdict

# ─────────────────────────────── ANSI Colors ──────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    CYAN   = "\033[96m"
    MAGENTA= "\033[95m"
    BLUE   = "\033[94m"
    WHITE  = "\033[97m"

def supports_color() -> bool:
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

USE_COLOR = supports_color()

def c(color: str, text: str) -> str:
    return f"{color}{text}{C.RESET}" if USE_COLOR else text

# ──────────────────────────────── Constants ───────────────────────────────────
BANNER = f"""
{C.CYAN}{C.BOLD}
 ██████╗ ██████╗  ██████╗ ██╗  ██╗██╗   ██╗███████╗██╗      ██████╗ ██╗    ██╗
 ██╔══██╗██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝██╔════╝██║     ██╔═══██╗██║    ██║
 ██████╔╝██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝ █████╗  ██║     ██║   ██║██║ █╗ ██║
 ██╔═══╝ ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝  ██╔══╝  ██║     ██║   ██║██║███╗██║
 ██║     ██║  ██║╚██████╔╝██╔╝ ██╗   ██║   ██║     ███████╗╚██████╔╝╚███╔███╔╝
 ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝
{C.RESET}{C.DIM}  v2.0 — Enhanced Async Proxy Checker — by S3RGI09{C.RESET}
"""

PROXY_SOURCES = {
    "http":   [
        "https://www.proxy-list.download/api/v1/get?type=http",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all",
    ],
    "https":  [
        "https://www.proxy-list.download/api/v1/get?type=https",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=https&timeout=10000&country=all&ssl=all&anonymity=all",
    ],
    "socks4": [
        "https://www.proxy-list.download/api/v1/get?type=socks4",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4&timeout=10000&country=all&ssl=all&anonymity=all",
    ],
    "socks5": [
        "https://www.proxy-list.download/api/v1/get?type=socks5",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=10000&country=all&ssl=all&anonymity=all",
    ],
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
]

# ──────────────────────────── Data Structures ─────────────────────────────────
@dataclass
class ProxyResult:
    proxy:    str
    status:   str          # "ok" | "timeout" | "proxy_error" | "error" | "bad_status"
    code:     Optional[int] = None
    latency:  Optional[float] = None
    error:    Optional[str] = None
    proxy_type: str = "http"
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def to_row(self) -> dict:
        return {
            "proxy":      self.proxy,
            "type":       self.proxy_type,
            "status":     self.status,
            "code":       self.code or "",
            "latency_s":  self.latency or "",
            "error":      self.error or "",
            "timestamp":  self.timestamp,
        }

# ─────────────────────────── Progress Tracker ─────────────────────────────────
class Progress:
    def __init__(self, total: int):
        self.total   = total
        self.done    = 0
        self.ok      = 0
        self.failed  = 0
        self.start   = time.time()
        self._lock   = asyncio.Lock()

    async def update(self, result: ProxyResult):
        async with self._lock:
            self.done += 1
            if result.ok:
                self.ok += 1
            else:
                self.failed += 1
            self._render(result)

    def _render(self, result: ProxyResult):
        elapsed  = time.time() - self.start
        rate     = self.done / elapsed if elapsed > 0 else 0
        pct      = (self.done / self.total) * 100
        eta      = (self.total - self.done) / rate if rate > 0 else 0
        bar_len  = 30
        filled   = int(bar_len * self.done / self.total)
        bar      = "█" * filled + "░" * (bar_len - filled)

        if result.ok:
            icon = c(C.GREEN, "✔")
            detail = c(C.GREEN, f"{result.proxy:<22} {result.latency:.2f}s")
        elif result.status == "timeout":
            icon = c(C.YELLOW, "⏱")
            detail = c(C.YELLOW, f"{result.proxy:<22} TIMEOUT")
        else:
            icon = c(C.RED, "✘")
            detail = c(C.RED, f"{result.proxy:<22} {result.status.upper()}")

        progress_line = (
            f"  {c(C.CYAN, bar)} {pct:5.1f}%  "
            f"{c(C.GREEN, str(self.ok))}✔ "
            f"{c(C.RED, str(self.failed))}✘  "
            f"{c(C.DIM, f'ETA {eta:.0f}s')}"
        )
        print(f"\r{' '*120}\r{icon} {detail}")
        print(f"\r{progress_line}", end="", flush=True)

# ───────────────────────────── Proxy Fetcher ──────────────────────────────────
def detect_proxy_type(proxy: str) -> str:
    pl = proxy.lower()
    if pl.startswith("socks5://"):
        return "socks5"
    if pl.startswith("socks4://"):
        return "socks4"
    if pl.startswith("https://"):
        return "https"
    return "http"

def fetch_proxies_sync(types: list[str]) -> list[tuple[str, str]]:
    """Download proxy lists synchronously (called once at startup)."""
    import requests

    proxies: dict[str, str] = {}  # proxy -> type

    sources = []
    for t in types:
        for url in PROXY_SOURCES.get(t, []):
            sources.append((t, url))

    print(c(C.CYAN, f"\n[*] Fetching proxies from {len(sources)} sources…\n"))

    for proxy_type, url in sources:
        try:
            res = requests.get(url, timeout=12)
            res.raise_for_status()
            lines = [l.strip() for l in res.text.strip().splitlines() if l.strip()]
            new_count = 0
            for line in lines:
                # strip any scheme prefix from raw lists
                clean = line.replace("http://","").replace("https://","") \
                            .replace("socks4://","").replace("socks5://","")
                if clean not in proxies:
                    proxies[clean] = proxy_type
                    new_count += 1
            print(f"  {c(C.GREEN,'+')} {new_count:>5} proxies  ← {c(C.DIM, url[:70])}")
        except Exception as e:
            print(f"  {c(C.RED,'!')} Error from {url[:60]}: {e}")

    items = list(proxies.items())
    print(c(C.CYAN, f"\n[*] Total unique proxies: {c(C.BOLD+C.WHITE, str(len(items)))}\n"))
    return items

def load_proxies_from_file(filepath: str) -> list[tuple[str, str]]:
    if not os.path.isfile(filepath):
        print(c(C.RED, f"[!] File not found: {filepath}"))
        return []
    with open(filepath) as f:
        lines = [l.strip() for l in f if l.strip()]
    pairs = []
    for line in lines:
        ptype = detect_proxy_type(line)
        clean = line.replace("http://","").replace("https://","") \
                    .replace("socks4://","").replace("socks5://","")
        pairs.append((clean, ptype))
    print(c(C.CYAN, f"[*] Loaded {len(pairs)} proxies from '{filepath}'\n"))
    return pairs

# ──────────────────────────── Async Checker ───────────────────────────────────
async def check_proxy(
    session: aiohttp.ClientSession,
    proxy: str,
    proxy_type: str,
    target_url: str,
    timeout: int,
    retries: int,
    progress: Progress,
    all_results: list,
) -> None:
    proxy_url = f"http://{proxy}"   # aiohttp uses http:// for the proxy connector regardless
    headers = {
        "User-Agent":      random.choice(USER_AGENTS),
        "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate",
        "Connection":      "keep-alive",
    }

    last_result: Optional[ProxyResult] = None

    for attempt in range(1, retries + 1):
        try:
            start = time.perf_counter()
            async with session.get(
                target_url,
                proxy=proxy_url,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=timeout),
                allow_redirects=True,
                ssl=False,
            ) as response:
                latency = round(time.perf_counter() - start, 3)
                if response.status == 200:
                    last_result = ProxyResult(proxy, "ok", response.status, latency, proxy_type=proxy_type)
                    break  # success – no need to retry
                else:
                    last_result = ProxyResult(proxy, "bad_status", response.status, latency, proxy_type=proxy_type)
                    # non-200 → retry might not help, break early
                    break

        except asyncio.TimeoutError:
            last_result = ProxyResult(proxy, "timeout", proxy_type=proxy_type)
        except aiohttp.ClientProxyConnectionError as e:
            last_result = ProxyResult(proxy, "proxy_error", error=str(e)[:80], proxy_type=proxy_type)
            break  # connection refused won't improve with retries
        except aiohttp.ClientConnectorError as e:
            last_result = ProxyResult(proxy, "proxy_error", error=str(e)[:80], proxy_type=proxy_type)
            break
        except aiohttp.ServerDisconnectedError:
            last_result = ProxyResult(proxy, "error", error="ServerDisconnected", proxy_type=proxy_type)
        except Exception as e:
            last_result = ProxyResult(proxy, "error", error=str(e)[:80], proxy_type=proxy_type)
            break

        if attempt < retries:
            await asyncio.sleep(0.5 * attempt)  # back-off before retry

    result = last_result or ProxyResult(proxy, "error", error="unknown", proxy_type=proxy_type)
    all_results.append(result)
    await progress.update(result)


async def run_checks(
    proxy_pairs: list[tuple[str, str]],
    target_url: str,
    timeout: int,
    concurrency: int,
    retries: int,
) -> list[ProxyResult]:
    results: list[ProxyResult] = []
    progress = Progress(len(proxy_pairs))

    connector = aiohttp.TCPConnector(
        limit=concurrency,
        limit_per_host=min(concurrency, 20),
        ssl=False,
        force_close=True,
        enable_cleanup_closed=True,
    )
    session_timeout = aiohttp.ClientTimeout(total=timeout + 5)

    async with aiohttp.ClientSession(connector=connector, timeout=session_timeout) as session:
        sem = asyncio.Semaphore(concurrency)

        async def guarded(proxy, ptype):
            async with sem:
                await check_proxy(session, proxy, ptype, target_url, timeout, retries, progress, results)

        tasks = [asyncio.create_task(guarded(p, t)) for p, t in proxy_pairs]
        await asyncio.gather(*tasks, return_exceptions=True)

    print()  # newline after progress bar
    return results

# ──────────────────────────── Output / Save ───────────────────────────────────
def print_summary(results: list[ProxyResult], elapsed: float):
    ok      = [r for r in results if r.ok]
    timeout = [r for r in results if r.status == "timeout"]
    err     = [r for r in results if not r.ok and r.status != "timeout"]

    if ok:
        latencies = [r.latency for r in ok if r.latency is not None]
        avg_lat = sum(latencies) / len(latencies)
        min_lat = min(latencies)
        max_lat = max(latencies)
    else:
        avg_lat = min_lat = max_lat = 0.0

    type_counts = defaultdict(int)
    for r in ok:
        type_counts[r.proxy_type] += 1

    print(f"\n{'─'*60}")
    print(c(C.BOLD + C.WHITE, "  SUMMARY"))
    print(f"{'─'*60}")
    print(f"  Total checked  : {c(C.WHITE, str(len(results)))}")
    print(f"  Working        : {c(C.GREEN, str(len(ok)))}")
    print(f"  Timeouts       : {c(C.YELLOW, str(len(timeout)))}")
    print(f"  Errors         : {c(C.RED, str(len(err)))}")
    print(f"  Elapsed        : {c(C.CYAN, f'{elapsed:.1f}s')}")
    if ok:
        print(f"  Latency avg    : {c(C.CYAN, f'{avg_lat:.3f}s')}")
        print(f"  Latency range  : {c(C.DIM, f'{min_lat:.3f}s — {max_lat:.3f}s')}")
    if type_counts:
        print(f"  By type        : " + "  ".join(
            f"{c(C.MAGENTA, t)}: {n}" for t, n in sorted(type_counts.items())
        ))
    print(f"{'─'*60}\n")

    if ok:
        print(c(C.GREEN + C.BOLD, "  TOP 10 FASTEST PROXIES:"))
        fastest = sorted(ok, key=lambda r: r.latency or 9999)[:10]
        for i, r in enumerate(fastest, 1):
            bar = "█" * int((1 - (r.latency / (max_lat or 1))) * 15) + "░" * 15
            bar = bar[:15]
            print(f"  {i:>2}. {c(C.WHITE, r.proxy):<26} {c(C.CYAN, f'{r.latency:.3f}s')}  {c(C.DIM, bar)}")
    print()


def save_results(results: list[ProxyResult], out_dir: str, export_format: str):
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    working = [r for r in results if r.ok]

    # Always save plain working list
    working_file = os.path.join(out_dir, f"working_{ts}.txt")
    with open(working_file, "w") as f:
        for r in sorted(working, key=lambda x: x.latency or 9999):
            f.write(f"{r.proxy}\n")

    # Full results in chosen format
    if export_format == "json":
        all_file = os.path.join(out_dir, f"results_{ts}.json")
        with open(all_file, "w") as f:
            json.dump([asdict(r) for r in results], f, indent=2)
    elif export_format == "csv":
        all_file = os.path.join(out_dir, f"results_{ts}.csv")
        with open(all_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0].to_row().keys()))
            writer.writeheader()
            for r in results:
                writer.writerow(r.to_row())
    else:  # txt
        all_file = os.path.join(out_dir, f"results_{ts}.txt")
        with open(all_file, "w") as f:
            for r in results:
                line = f"{r.proxy} | {r.proxy_type} | {r.status.upper()}"
                if r.code:
                    line += f" | HTTP {r.code}"
                if r.latency:
                    line += f" | {r.latency:.3f}s"
                if r.error:
                    line += f" | {r.error}"
                f.write(line + "\n")

    print(c(C.GREEN, f"  [✔] Working proxies saved → {working_file}"))
    print(c(C.GREEN, f"  [✔] Full results saved    → {all_file}\n"))

# ─────────────────────────────── CLI / Main ───────────────────────────────────
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="proxyflow",
        description="ProxyFlow v2.0 — High-performance async proxy checker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("-u", "--url",         default=None,           help="Target URL to test against")
    p.add_argument("-f", "--file",        default=None,           help="Load proxies from a local file")
    p.add_argument("-c", "--concurrency", type=int, default=100,  help="Max concurrent connections (default: 100)")
    p.add_argument("-t", "--timeout",     type=int, default=10,   help="Timeout per request in seconds (default: 10)")
    p.add_argument("-r", "--retries",     type=int, default=2,    help="Retry attempts on timeout (default: 2)")
    p.add_argument("-o", "--output",      default="output",       help="Output directory (default: ./output)")
    p.add_argument("--format",            choices=["txt","json","csv"], default="txt",
                                                                  help="Export format for full results (default: txt)")
    p.add_argument("--types",             default="http,https,socks4,socks5",
                                                                  help="Proxy types to fetch (comma-separated)")
    p.add_argument("--no-shuffle",        action="store_true",    help="Disable proxy list shuffling")
    return p.parse_args()


def interactive_setup(args: argparse.Namespace) -> argparse.Namespace:
    """Fill in missing args interactively."""
    if not args.url:
        args.url = input(c(C.CYAN, "  Target URL [https://httpbin.org/ip]: ")).strip()
        if not args.url:
            args.url = "https://httpbin.org/ip"

    if not args.file:
        print(c(C.CYAN, "\n  Proxy source:"))
        print("    1) Download from online lists")
        print("    2) Load from local file")
        choice = input(c(C.CYAN, "  Choose [1/2]: ")).strip()
        if choice == "2":
            args.file = input(c(C.CYAN, "  File path: ")).strip()

    conc = input(c(C.CYAN, f"  Concurrency [{args.concurrency}]: ")).strip()
    if conc.isdigit():
        args.concurrency = int(conc)

    fmt = input(c(C.CYAN, f"  Export format [txt/json/csv] [{args.format}]: ")).strip().lower()
    if fmt in ("txt", "json", "csv"):
        args.format = fmt

    return args


def main():
    print(BANNER)

    args = parse_args()

    # If running without CLI arguments, switch to interactive mode
    if len(sys.argv) == 1:
        args = interactive_setup(args)

    # ── Load proxies ──────────────────────────────────────────────────────────
    if args.file:
        proxy_pairs = load_proxies_from_file(args.file)
    else:
        types = [t.strip() for t in args.types.split(",") if t.strip()]
        proxy_pairs = fetch_proxies_sync(types)

    if not proxy_pairs:
        print(c(C.RED, "[!] No proxies loaded. Exiting."))
        sys.exit(1)

    if not args.no_shuffle:
        random.shuffle(proxy_pairs)

    print(c(C.BOLD, f"  Target      : {c(C.WHITE, args.url)}"))
    print(c(C.BOLD, f"  Proxies     : {c(C.WHITE, str(len(proxy_pairs)))}"))
    print(c(C.BOLD, f"  Concurrency : {c(C.WHITE, str(args.concurrency))}"))
    print(c(C.BOLD, f"  Timeout     : {c(C.WHITE, str(args.timeout)+'s')}"))
    print(c(C.BOLD, f"  Retries     : {c(C.WHITE, str(args.retries))}"))
    print(c(C.BOLD, f"  Export fmt  : {c(C.WHITE, args.format)}"))
    print()

    # ── Graceful shutdown on Ctrl+C ───────────────────────────────────────────
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    def _shutdown(sig, frame):
        print(c(C.YELLOW, "\n\n[!] Interrupted. Saving partial results…"))
        for task in asyncio.all_tasks(loop):
            task.cancel()

    signal.signal(signal.SIGINT, _shutdown)

    # ── Run ───────────────────────────────────────────────────────────────────
    t0 = time.time()
    try:
        results = loop.run_until_complete(
            run_checks(
                proxy_pairs,
                target_url=args.url,
                timeout=args.timeout,
                concurrency=args.concurrency,
                retries=args.retries,
            )
        )
    except asyncio.CancelledError:
        results = []
    finally:
        loop.close()

    elapsed = time.time() - t0

    if results:
        print_summary(results, elapsed)
        save_results(results, args.output, args.format)
    else:
        print(c(C.YELLOW, "[!] No results to save."))


if __name__ == "__main__":
    main()
