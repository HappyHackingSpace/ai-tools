#!/usr/bin/env python3
"""Keep README.md stats in sync and validate tool entries.

Usage:
    python3 scripts/readme_stats.py           # rewrite the generated blocks in README.md
    python3 scripts/readme_stats.py --check   # validate entries; exit 1 on errors

Generated blocks (do not edit by hand):
    <!-- tools-badge:start --> ... <!-- tools-badge:end -->
    <!-- categories:start --> ... <!-- categories:end -->

Tools are the "- **[Name](url)** - Description" lines under "## Category"
headings between <!-- list:start --> and <!-- list:end -->.

Only the Python standard library is used.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

README = Path(__file__).resolve().parent.parent / "README.md"

CATEGORY_RE = re.compile(r"^##\s+(.+?)\s*$")
LIST_START, LIST_END = "<!-- list:start -->", "<!-- list:end -->"
ENTRY_PREFIX = "- **["
ENTRY_RE = re.compile(
    r"^- \*\*\[(?P<name>[^\]]+)\]\((?P<url>https?://[^)\s]+)\)\*\* - (?P<desc>\S.*\S)$"
)
TRACKING_RE = re.compile(r"[?&](utm_[\w.-]*|ref|fbclid|gclid|mc_cid|mc_eid)=", re.I)
BULLET_RE = re.compile(r"^\s*[-*+]\s+\S")
MAX_DESC = 300


def slugify(heading: str) -> str:
    """GitHub-style anchor for a heading."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def norm_url(url: str) -> str:
    parts = urlsplit(url)
    host = parts.netloc.lower().removeprefix("www.")
    path = parts.path.rstrip("/")
    return f"{host}{path}".lower()


def parse(text: str):
    categories: list[dict] = []
    errors: list[str] = []
    current = None
    in_code = False
    in_list = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip() == LIST_START:
            in_list = True
            continue
        if line.strip() == LIST_END:
            in_list, current = False, None
            continue
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = CATEGORY_RE.match(line) if in_list else None
        if m:
            current = {"title": m.group(1), "entries": []}
            categories.append(current)
            continue
        is_entry = line.startswith(ENTRY_PREFIX) or (in_list and current is not None and BULLET_RE.match(line))
        if not is_entry:
            continue
        if not in_list or current is None:
            errors.append(f"L{lineno}: entry outside a category")
            continue
        em = ENTRY_RE.match(line)
        if not em:
            errors.append(
                f"L{lineno}: bad format, expected '- **[Name](https://...)** - Description.' -> {line[:80]}"
            )
            continue
        entry = {**em.groupdict(), "line": lineno, "category": current["title"]}
        if TRACKING_RE.search(entry["url"]):
            errors.append(f"L{lineno}: remove tracking/referral parameters from URL ({entry['name']})")
        if len(entry["desc"]) > MAX_DESC:
            errors.append(f"L{lineno}: description longer than {MAX_DESC} chars ({entry['name']})")
        current["entries"].append(entry)

    seen_url: dict[str, dict] = {}
    seen_name: dict[str, dict] = {}
    for cat in categories:
        for e in cat["entries"]:
            for key, seen, label in ((norm_url(e["url"]), seen_url, "URL"), (e["name"].lower(), seen_name, "name")):
                if key in seen:
                    first = seen[key]
                    errors.append(
                        f"L{e['line']}: duplicate {label} '{e['name']}' (already listed on L{first['line']} in {first['category']})"
                    )
                else:
                    seen[key] = e
    return categories, errors


def render(categories) -> tuple[str, str]:
    total = sum(len(c["entries"]) for c in categories)
    badge = f"[![Tools](https://img.shields.io/badge/tools-{total}-6f42c1?style=flat-square)](#categories)"
    rows = ["| Category | Tools |", "|---|---:|"]
    for c in categories:
        rows.append(f"| [{c['title']}](#{slugify(c['title'])}) | {len(c['entries'])} |")
    rows.append(f"| **Total** | **{total}** |")
    return badge, "\n".join(rows)


def replace_block(text: str, name: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {name}:start -->)(.*?)(<!-- {name}:end -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"README.md is missing the '<!-- {name}:start/end -->' markers")
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text, count=1)


def main() -> int:
    check = "--check" in sys.argv[1:]
    text = README.read_text(encoding="utf-8")
    categories, errors = parse(text)
    if not categories:
        errors.append(f"no '## Category' headings found between {LIST_START} and {LIST_END}")

    badge, table = render(categories)
    updated = replace_block(replace_block(text, "tools-badge", badge), "categories", table)

    total = sum(len(c["entries"]) for c in categories)
    print(f"{total} tools in {len(categories)} categories")
    for c in categories:
        print(f"  {len(c['entries']):>3}  {c['title']}")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
            if check:
                print(f"::error file=README.md::{e}")

    if check:
        if updated != text:
            # Counts are refreshed automatically after merge, so contributors don't need to.
            print(
                "\nnote: stats blocks are out of date. Contributors don't need to fix this; "
                "maintainers refresh them with `python3 scripts/readme_stats.py` "
                "(the README stats workflow does it automatically on main)."
            )
        return 1 if errors else 0

    if updated != text:
        README.write_text(updated, encoding="utf-8")
        print("\nREADME.md updated.")
    else:
        print("\nREADME.md already up to date.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
