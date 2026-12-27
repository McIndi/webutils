"""Write or check the package table in THIRD_PARTY_NOTICES.md.

    python tools/notices.py --write
    python tools/notices.py --check

The table is built from sbom/vendored.cdx.json. The check passes only when
the table in the file equals what --write would produce, and every licence
file named in the SBOM exists in sbom/licenses. The text outside the table
is written by hand and kept.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_licenses  # noqa: E402

NOTICES = ROOT / "THIRD_PARTY_NOTICES.md"
VENDORED = ROOT / "sbom" / "vendored.cdx.json"
START = "<!-- packages:start -->"
END = "<!-- packages:end -->"


def _lic(comp: dict) -> str:
    return "; ".join(check_licenses._declared(comp)) or "unknown"


def _prop(comp: dict, name: str) -> str:
    for p in comp.get("properties", []):
        if p["name"] == name:
            return p["value"]
    return ""


def table(bom: dict) -> str:
    rows = ["| Name | Version | Declared licence | Used under | Where | Used by |",
            "| --- | --- | --- | --- | --- | --- |"]
    for c in sorted(bom["components"], key=lambda c: (c["name"].lower(), c.get("version", ""))):
        where = "inside " + _prop(c, "webutils:inside") if _prop(c, "webutils:inside") else "CDN"
        rows.append(f"| {c['name']} | {c.get('version', '')} | {_lic(c)} | "
                    f"{_prop(c, 'webutils:used-under')} | {where} | "
                    f"{_prop(c, 'webutils:used-by')} |")
    return "\n".join(rows)


def reviewed() -> str:
    return "\n".join(f"* `{n} {v}`: used under {e['chosen']}. {e['reason']}"
                     for (n, v), e in sorted(check_licenses.REVIEWED_PACKAGES.items()))


def block(bom: dict) -> str:
    return (f"{START}\n{table(bom)}\n\nReviewed entries, by exact version "
            f"(`REVIEWED_PACKAGES` in `tools/check_licenses.py`):\n\n{reviewed()}\n{END}")


_BLOCK = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)


def check() -> list[str]:
    if not NOTICES.exists():
        return ["THIRD_PARTY_NOTICES.md is missing"]
    bom = json.loads(VENDORED.read_text(encoding="utf-8"))
    m = _BLOCK.search(NOTICES.read_text(encoding="utf-8"))
    if not m:
        return [f"THIRD_PARTY_NOTICES.md has no {START} ... {END} block"]
    problems = []
    if m.group(0) != block(bom):
        problems.append("the package table is out of date; run python tools/notices.py --write")
    for c in bom["components"]:
        for key in ("webutils:licence-file",):
            f = _prop(c, key)
            if f and not (ROOT / "sbom" / "licenses" / f).exists():
                problems.append(f"{c['name']}: licence file sbom/licenses/{f} is missing")
    for c in bom["components"]:
        if not _prop(c, "webutils:licence-file"):
            problems.append(f"{c['name']} {c.get('version', '')}: no webutils:licence-file in the SBOM")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.write == args.check:
        ap.error("give exactly one of --write or --check")
    if args.write:
        bom = json.loads(VENDORED.read_text(encoding="utf-8"))
        text = NOTICES.read_text(encoding="utf-8")
        NOTICES.write_text(_BLOCK.sub(lambda _: block(bom), text), encoding="utf-8", newline="\n")
        print(f"wrote the table in {NOTICES.name}")
        return 0
    problems = check()
    for p in problems:
        print(p)
    if problems:
        return 1
    print("THIRD_PARTY_NOTICES.md matches the SBOM.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
