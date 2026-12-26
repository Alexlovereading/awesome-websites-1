#!/usr/bin/env python3
"""Check every external link in README.md and write a Markdown report.

Rules:
  * 2xx/3xx            -> ok
  * 401/403/405/406/429/451/999 -> protected (bot protection, not a dead link)
  * 5xx                -> server warning (transient, not counted as dead)
  * timeouts / connection failures after retries -> unreachable warning (not counted as dead)
  * other 4xx / DNS resolution failures -> dead (exit code 1)

Uses only the Python standard library. Falls back to curl when the system has
it and urllib cannot complete a request (TLS quirks, HTTP/2-only hosts, ...).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import http.client
import os
import re
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_README = ROOT / "README.md"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

ENTRY_RE = re.compile(
    r"^- \*\*\[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)\*\*\s*[—–-]\s*(?P<description>.+)$"
)
LINK_RE = re.compile(r"(?<!!)\[(?P<text>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)")
SKIP_SECTIONS = {"contents", "start here", "how this list is curated", "contributing", "about"}
PROTECTED_CODES = {401, 403, 405, 406, 429, 451, 999}


def parse_readme(readme: str) -> list[dict]:
    """Return every unique external link in the README, enriched with category/name."""
    category = None
    entries: list[dict] = []
    for line in readme.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            category = None if heading.lower() in SKIP_SECTIONS else heading
            continue
        match = ENTRY_RE.match(line.strip())
        if match and category:
            entries.append(
                {
                    "name": match.group("name").strip(),
                    "url": match.group("url").strip(),
                    "category": category,
                    "description": match.group("description").strip(),
                }
            )

    targets: OrderedDict[str, dict] = OrderedDict()
    for entry in entries:
        targets.setdefault(entry["url"], dict(entry))
    for match in LINK_RE.finditer(readme):
        text = re.sub(r"[*_`]", "", match.group("text")).strip()
        url = match.group("url").strip()
        if url not in targets:
            targets[url] = {
                "name": text or url,
                "url": url,
                "category": "",
                "description": "",
            }
    return list(targets.values())


def classify(status: int) -> str:
    if 200 <= status < 400:
        return "ok"
    if status in PROTECTED_CODES:
        return "protected"
    if 500 <= status < 600:
        return "server"
    return "dead"


def build_result(
    target: dict,
    status: int | None,
    final_url: str | None,
    detail: str,
    via: str,
    state: str | None = None,
) -> dict:
    if state is None:
        state = classify(status) if status is not None else "dead"
    return {
        **target,
        "status": status,
        "state": state,
        "final_url": final_url or target["url"],
        "detail": detail,
        "via": via,
    }


def urllib_request(url: str, timeout: float) -> tuple[int, str]:
    request = urllib.request.Request(url, headers=HEADERS, method="GET")
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
        status = getattr(response, "status", None) or response.getcode()
        try:
            response.read(256)
        except Exception:  # noqa: BLE001 - status is what matters
            pass
        return int(status), response.geturl()


def curl_request(url: str, timeout: float) -> tuple[int | None, str | None, str | None, int | None]:
    command = [
        "curl",
        "-sS",
        "-L",
        "-o",
        os.devnull,
        "-w",
        "%{http_code} %{url_effective}",
        "--max-time",
        str(timeout),
        "--connect-timeout",
        str(min(20, timeout)),
        "--compressed",
        "-A",
        USER_AGENT,
        url,
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout + 15, check=False
        )
    except FileNotFoundError:
        return None, None, "curl not installed", None
    except subprocess.TimeoutExpired:
        return None, None, "curl timed out", 28

    output = result.stdout.strip()
    parts = output.split(" ", 1) if output else []
    code = int(parts[0]) if parts and parts[0].isdigit() else 0
    final_url = parts[1].strip() if len(parts) > 1 else url
    if code == 0:
        error = (result.stderr or f"curl exit {result.returncode}").strip().splitlines()
        return None, None, error[-1] if error else "no HTTP response", result.returncode
    return code, final_url, None, 0


def check_url(target: dict, timeout: float) -> dict:
    url = target["url"]
    last_error = "unknown error"
    dns_failure = False

    for attempt in range(2):
        try:
            status, final_url = urllib_request(url, timeout)
            if 500 <= status < 600 and attempt == 0:
                time.sleep(1.0)
                continue
            return build_result(target, status, final_url, f"HTTP {status}", "urllib")
        except urllib.error.HTTPError as exc:
            status = int(exc.code)
            final_url = exc.geturl() if hasattr(exc, "geturl") else url
            try:
                exc.close()
            except Exception:  # noqa: BLE001
                pass
            if 500 <= status < 600 and attempt == 0:
                time.sleep(1.0)
                continue
            return build_result(target, status, final_url, f"HTTP {status}", "urllib")
        except (urllib.error.URLError, TimeoutError, OSError, ssl.SSLError, http.client.HTTPException) as exc:
            reason = getattr(exc, "reason", exc)
            last_error = str(reason) or exc.__class__.__name__
            dns_failure = isinstance(reason, socket.gaierror) or isinstance(exc, socket.gaierror)
            if attempt == 0:
                time.sleep(0.8)

    curl_error = None
    curl_exit: int | None = None
    for curl_attempt in range(2):
        status, final_url, curl_error, curl_exit = curl_request(url, timeout)
        if status is not None:
            if 500 <= status < 600 and curl_attempt == 0:
                time.sleep(0.8)
                continue
            return build_result(target, status, final_url, f"HTTP {status}", "curl")
        if curl_attempt == 0:
            time.sleep(1.0)

    detail = f"unreachable: {curl_error or last_error}"
    # Hosts that time out or refuse connections from CI runners are flagged as warnings,
    # not dead links. Only a definite DNS failure counts as dead when no HTTP status exists.
    is_dns_failure = curl_exit == 6 or dns_failure
    state = "dead" if is_dns_failure else "unreachable"
    return build_result(target, None, None, detail, "curl", state=state)


def escape_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def format_result(result: dict) -> str:
    status = result["status"]
    code = f"HTTP {status}" if status is not None else "no response"
    via = f" via {result['via']}" if result["via"] else ""
    return f"{code}{via} — {result['detail']}" if result["detail"] != f"HTTP {status}" else f"{code}{via}"


def render_report(results: list[dict], readme_label: str) -> str:
    counts = {"ok": 0, "protected": 0, "server": 0, "unreachable": 0, "dead": 0}
    for result in results:
        counts[result["state"]] += 1

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Link check report",
        "",
        f"Checked **{len(results)}** unique external links in `{readme_label}` on {now}: "
        f"**{counts['ok']} OK**, **{counts['protected']} protected**, "
        f"**{counts['server']} server warnings**, **{counts['unreachable']} unreachable**, "
        f"**{counts['dead']} dead**.",
        "",
    ]

    dead = [r for r in results if r["state"] == "dead"]
    lines.append("## Dead links")
    lines.append("")
    if dead:
        lines.append("| Site | Category | URL | Result |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for result in dead:
            lines.append(
                f"| **{escape_cell(result['name'])}** | {escape_cell(result['category'] or '—')} "
                f"| {escape_cell(result['url'])} | {escape_cell(format_result(result))} |"
            )
    else:
        lines.append("_No dead links found._")
    lines.append("")

    server = [r for r in results if r["state"] == "server"]
    if server:
        lines.append("## Server warnings (not counted as dead)")
        lines.append("")
        lines.append("| Site | URL | Result |")
        lines.append("| :--- | :--- | :--- |")
        for result in server:
            lines.append(
                f"| **{escape_cell(result['name'])}** | {escape_cell(result['url'])} "
                f"| {escape_cell(format_result(result))} |"
            )
        lines.append("")

    unreachable = [r for r in results if r["state"] == "unreachable"]
    if unreachable:
        lines.append("## Unreachable / timeouts (not counted as dead)")
        lines.append("")
        lines.append("| Site | URL | Result |")
        lines.append("| :--- | :--- | :--- |")
        for result in unreachable:
            lines.append(
                f"| **{escape_cell(result['name'])}** | {escape_cell(result['url'])} "
                f"| {escape_cell(format_result(result))} |"
            )
        lines.append("")

    protected = [r for r in results if r["state"] == "protected"]
    if protected:
        lines.append("## Protected / access restricted (not counted as dead)")
        lines.append("")
        lines.append("| Site | URL | Result |")
        lines.append("| :--- | :--- | :--- |")
        for result in protected:
            lines.append(
                f"| **{escape_cell(result['name'])}** | {escape_cell(result['url'])} "
                f"| {escape_cell(format_result(result))} |"
            )
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("Generated by `scripts/check_links.py`.")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--report", type=Path, default=None, help="write a Markdown report to this path")
    parser.add_argument("--timeout", type=float, default=20.0, help="per-request timeout in seconds")
    parser.add_argument("--workers", type=int, default=16, help="parallel checks")
    args = parser.parse_args()

    readme_path: Path = args.readme
    readme = readme_path.read_text(encoding="utf-8")
    targets = parse_readme(readme)
    if not targets:
        print("No external links found in README.", file=sys.stderr)
        return 2

    print(f"Checking {len(targets)} links from {readme_path.name} ({args.workers} workers, {args.timeout:.0f}s timeout)...")
    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(check_url, target, args.timeout): target for target in targets}
        for future in concurrent.futures.as_completed(futures):
            target = futures[future]
            try:
                result = future.result()
            except Exception as exc:  # noqa: BLE001
                result = build_result(target, None, None, f"checker error: {exc}", "checker")
            results.append(result)
            if result["state"] != "ok":
                print(f"  [{result['state']}] {result['url']} ({format_result(result)})")

    order = {target["url"]: index for index, target in enumerate(targets)}
    results.sort(key=lambda item: order.get(item["url"], 0))
    counts = {"ok": 0, "protected": 0, "server": 0, "unreachable": 0, "dead": 0}
    for result in results:
        counts[result["state"]] += 1

    report = render_report(results, readme_path.name)
    if args.report:
        args.report.write_text(report, encoding="utf-8", newline="\n")
        print(f"Report written to {args.report}")

    print(
        f"Done: {counts['ok']} OK, {counts['protected']} protected, "
        f"{counts['server']} server warnings, {counts['unreachable']} unreachable, "
        f"{counts['dead']} dead (of {len(results)} links)."
    )
    if counts["dead"]:
        print("Dead links found:", file=sys.stderr)
        for result in results:
            if result["state"] == "dead":
                print(f"  - {result['name']}: {result['url']} ({format_result(result)})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
