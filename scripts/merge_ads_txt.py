#!/usr/bin/env python3
"""Merge a manager-supplied ads.txt (e.g. Newor Media's) into the root ads.txt.

Usage: python3 scripts/merge_ads_txt.py path/to/newor-ads.txt

The manager file is kept in its original order (header variables, section
comments, blank lines). Exact repeats of a record line are dropped after the
first occurrence. Records from the current root ads.txt that the manager file
does not already cover (same domain, account id, relationship and cert id,
ignoring comments) are appended at the end.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "ads.txt"


def clean(line: str) -> str:
    # Some generated files contain NBSPs, which strict ads.txt parsers read as
    # part of the relationship field ("DIRECT\xa0").
    return line.replace("\ufeff", "").replace("\xa0", " ").rstrip()


def is_record(line: str) -> bool:
    return bool(line) and not line.startswith("#") and "=" not in line.split("#", 1)[0]


def record_key(line: str) -> tuple[str, ...]:
    fields = [f.strip() for f in line.split("#", 1)[0].split(",")]
    fields[0] = fields[0].lower()
    if len(fields) > 2:
        fields[2] = fields[2].upper()
    if len(fields) > 3:
        fields[3] = fields[3].lower()
    return tuple(f for f in fields if f)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    manager = [clean(l) for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()]
    existing = [clean(l) for l in TARGET.read_text(encoding="utf-8").splitlines()]

    out: list[str] = []
    seen_lines: set[str] = set()
    covered: set[tuple[str, ...]] = set()
    dropped = 0
    for line in manager:
        if is_record(line):
            if line in seen_lines:
                dropped += 1
                continue
            seen_lines.add(line)
            covered.add(record_key(line))
        out.append(line)

    extra = []
    for line in existing:
        if is_record(line) and record_key(line) not in covered:
            covered.add(record_key(line))
            extra.append(line)
    if extra:
        out += ["", "#Existing tubzi.org entries"] + extra

    while out and not out[-1]:
        out.pop()
    TARGET.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(
        f"manager lines: {len(manager)}, duplicate records dropped: {dropped}, "
        f"existing lines: {len(existing)}, existing records kept: {len(extra)}, "
        f"ads.txt lines: {len(out)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
