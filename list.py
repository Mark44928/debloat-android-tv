#!/data/data/com.termux/files/usr/bin/env python3
"""debloat-android-tv package list — print every package documented in the README.

Read-only. No root, no device. Extracts `com.*` / `org.*` / `net.*` /
`android.*` package IDs from README.md so you can see what the scripts cover.
Wildcard tokens (e.g. the `uk.co.freeview.*` prefix family) are skipped —
they are family prefixes, not installable package IDs.

Usage:
    python3 list.py            # list packages
    python3 list.py --count    # just the count
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(HERE, "README.md")
PKG_RE = re.compile(r"\b(?:com|org|net|android)\.[a-zA-Z0-9_]+(?:\.[a-zA-Z0-9_]+)*\b")


def main(argv):
    with open(README, encoding="utf-8") as fh:
        text = fh.read()
    found = set()
    for m in PKG_RE.finditer(text):
        # A match immediately followed by ".*" is a wildcard prefix family
        # (e.g. com.android.*), not a concrete package name — skip it.
        if text[m.end():].startswith(".*"):
            continue
        found.add(m.group(0))
    pkgs = sorted(found)
    if "--count" in argv:
        print(len(pkgs))
        return 0
    for p in pkgs:
        print(p)
    print(f"\n{len(pkgs)} packages documented", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))