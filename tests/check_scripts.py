#!/data/data/com.termux/files/usr/bin/env python3
"""Cross-check the debloat scripts against the README tables.

Guards the failure modes where docs and scripts drift apart (both the
``com.*`` and the ``android.*`` namespaces):
  * every package in the README's Safe/No-Mic tables must appear in the
    matching script (Safe -> debloat-safe.sh, No-Mic -> debloat.sh),
  * DO NOT TOUCH packages must never leak into either debloat script,
  * the scripts must not reference packages the README never mentions,
  * restore.sh must cover the union of both debloat scripts,
  * the caution-tier package must not be in either debloat script.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"

# Backticked, well-formed package tokens (no wildcards).
PKG_TOKEN = re.compile(r"`([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+)`")
DOC_PREFIXES = ("com.", "org.", "android.")


def _tokens(line: str) -> set[str]:
    found = set()
    for m in PKG_TOKEN.finditer(line):
        tok = m.group(1)
        if tok.startswith(DOC_PREFIXES) and "*" not in tok:
            found.add(tok)
    return found


def readme_packages() -> set[str]:
    return set().union(*(_tokens(ln) for ln in README.read_text(encoding="utf-8").splitlines()))


def readme_section_packages(heading_prefix: str) -> set[str]:
    """Package tokens inside the ``## <heading_prefix>...`` section only."""
    found: set[str] = set()
    inside = False
    for ln in README.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            inside = ln.startswith("## " + heading_prefix)
            continue
        if inside:
            found |= _tokens(ln)
    return found


def script_packages(name: str) -> set[str]:
    text = (ROOT / name).read_text(encoding="utf-8")
    return set(re.findall(r"^\s+((?:com|android)\.[a-z0-9_.]+)\s*$", text, re.M))


def main() -> int:
    failures: list[str] = []
    docs = readme_packages()

    for script in ("debloat.sh", "debloat-safe.sh", "restore.sh"):
        pkgs = script_packages(script)
        if not pkgs:
            failures.append(f"{script}: no packages parsed")
        unknown = pkgs - docs
        if unknown:
            failures.append(f"{script}: packages absent from README: {sorted(unknown)}")

    # README table -> script direction: documented packages must ship in the
    # matching script, or the scripts silently remove less than promised.
    missing_safe = readme_section_packages("Safe to Remove") - script_packages("debloat-safe.sh")
    if missing_safe:
        failures.append(f"README Safe table: packages missing from debloat-safe.sh: {sorted(missing_safe)}")
    missing_nomic = readme_section_packages("No-Mic Graveyard") - script_packages("debloat.sh")
    if missing_nomic:
        failures.append(f"README No-Mic table: packages missing from debloat.sh: {sorted(missing_nomic)}")

    # DO NOT TOUCH packages must never be removable by a debloat script.
    debloat_union = script_packages("debloat.sh") | script_packages("debloat-safe.sh")
    leaked = readme_section_packages("DO NOT TOUCH") & debloat_union
    if leaked:
        failures.append(f"DO NOT TOUCH packages leaked into debloat scripts: {sorted(leaked)}")

    # restore.sh must cover the union of both debloat scripts
    restored = script_packages("restore.sh")
    unrecoverable = debloat_union - restored
    if unrecoverable:
        failures.append(f"restore.sh: missing packages the debloat scripts remove: {sorted(unrecoverable)}")

    # the caution-tier package must not be in either debloat script
    caution = "com.google.android.tv.remote.service"
    if caution in script_packages("debloat.sh") or caution in script_packages("debloat-safe.sh"):
        failures.append(f"{caution} is the caution tier — scripts must not remove it")

    if failures:
        print("script check FAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("script check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())