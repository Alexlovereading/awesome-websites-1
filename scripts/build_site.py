#!/usr/bin/env python3
"""Build the static Awesome Websites site in docs/ from README.md."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_README = ROOT / "README.md"
DEFAULT_OUT = ROOT / "docs"
TEMPLATE_PATH = Path(__file__).resolve().parent / "site_template.html"
SKIP_SECTIONS = {"contents", "start here", "how this list is curated", "contributing", "about"}

ENTRY_RE = re.compile(
    r"^- \*\*\[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)\*\*\s*[—–-]\s*(?P<description>.+)$"
)
ITALIC_RE = re.compile(r"^\*(?P<text>[^*].*)\*$")


def parse_readme(readme: str) -> dict:
    categories: list[dict] = []
    current: dict | None = None
    for line in readme.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading.lower() in SKIP_SECTIONS:
                current = None
                continue
            current = {"name": heading, "description": "", "sites": []}
            categories.append(current)
            continue
        if current is None:
            continue
        stripped = line.strip()
        if not current["description"] and not current["sites"]:
            italic = ITALIC_RE.match(stripped)
            if italic:
                current["description"] = italic.group("text").strip()
                continue
        match = ENTRY_RE.match(stripped)
        if match:
            current["sites"].append(
                {
                    "name": match.group("name").strip(),
                    "url": match.group("url").strip(),
                    "description": match.group("description").strip(),
                }
            )

    categories = [category for category in categories if category["sites"]]
    if not categories:
        raise RuntimeError("No site entries found in README.md")

    seen_urls: set[str] = set()
    seen_names: set[str] = set()
    for category in categories:
        for site in category["sites"]:
            if site["url"] in seen_urls:
                raise RuntimeError(f"Duplicate URL in README.md: {site['url']}")
            if site["name"].lower() in seen_names:
                raise RuntimeError(f"Duplicate name in README.md: {site['name']}")
            seen_urls.add(site["url"])
            seen_names.add(site["name"].lower())

    total = sum(len(category["sites"]) for category in categories)
    return {"title": "Awesome Websites", "total": total, "categories": categories}


def render_site(data: dict) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return template.replace("__SITES_JSON__", payload.replace("</", "<\\/"))


def write_site(data: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    index = out_dir / "index.html"
    index.write_text(render_site(data), encoding="utf-8", newline="\n")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    return index


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    data = parse_readme(args.readme.read_text(encoding="utf-8"))
    index = write_site(data, args.out)
    counts = ", ".join(f"{category['name']}: {len(category['sites'])}" for category in data["categories"])
    print(f"Built {index} ({index.stat().st_size:,} bytes) from {args.readme.name}")
    print(f"{data['total']} sites in {len(data['categories'])} categories — {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
