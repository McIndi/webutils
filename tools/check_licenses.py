"""Allow-list licence check for the libraries the WebUtils apps load.

WebUtils is static HTML. Nothing is installed and no library is copied into
the repository: the pages load a few libraries from a CDN at run time. So the
check has three parts.

1. sbom/vendored.cdx.json (hand-written CycloneDX 1.6) lists each library
   with its licence. Every licence must pass the allow list below.
2. Every CDN URL in docs/*.html must be listed in that SBOM as an
   externalReferences "distribution" URL, and every URL listed there must be
   used by a page. A new or changed library fails until the SBOM is updated.
   A script or stylesheet from any other host fails.
3. Every entry in package-lock.json (the Playwright test tools, which do not
   ship) must pass the allow list too.

Run it from anywhere, with no packages installed:

    python tools/check_licenses.py

Policy (McIndi, approved 2026-12-23). Accepted without review: MIT, MIT-0,
BSD-2-Clause, BSD-3-Clause, ISC, Zlib, 0BSD, Unlicense, CC0-1.0, Apache-2.0,
PSF, HPND, ZPL-2.1, TCL, BlueOak-1.0.0, OLDAP-2.8. LGPL, MPL-2.0, dual
licences with an option outside this list, CC BY and entries with no licence
need a REVIEWED_PACKAGES entry for the exact version, with the reason. GPL,
AGPL, SSPL, EUPL, CC BY-SA/NC/ND and non-commercial terms stay blocked.

Rules. A licence passes only if every declaration is accepted.

* A declaration is one entry of ALLOWED (known permissive identifiers and
  their usual spellings), or an SPDX expression where every AND operand and
  every OR option is accepted. So "Apache-2.0 OR BSD-3-Clause" passes, and
  "MIT OR GPL-3.0-or-later" fails until a REVIEWED_PACKAGES entry names the
  licence chosen.
* In an expression, a leaf that is not allowed must still look like one plain
  SPDX id. A leaf with spaces, ";", "/" or "," is malformed and fails.
* Everything else fails closed: GPL or AGPL outside an accepted OR, WITH
  exceptions, LicenseRef-*, UNKNOWN, semicolons, slashes, commas, unbalanced
  or empty expressions, and a missing licence.
* AND and OR count only as separate uppercase words. "Foo-AND" is one id.
* To accept an entry after a manual check, add (lower-case name, exact
  version): "reason" to REVIEWED_PACKAGES. A new version needs a new entry.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_SPDX = [
    "MIT", "MIT-0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Apache-2.0",
    "PSF-2.0", "Zlib", "Unlicense", "0BSD", "Python-2.0", "HPND", "ZPL-2.1",
    "TCL", "BlueOak-1.0.0", "OLDAP-2.8",
    "CC0-1.0", "CNRI-Python",
]

_LEGACY = [
    "MIT License", "BSD", "BSD License", "BSD 2-Clause", "BSD 3-Clause",
    "BSD 2-Clause License", "BSD 3-Clause License", "New BSD License",
    "Simplified BSD License", "Apache 2.0", "Apache License 2.0",
    "Apache License, Version 2.0", "Apache Software License", "Apache-2",
    "ISC License", "ISC License (ISCL)", "PSF", "Python Software Foundation License",
    "zlib/libpng License",
    "The Unlicense (Unlicense)", "Public Domain", "Zope Public License", "Historical Permission Notice and Disclaimer (HPND)",
]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


ALLOWED = {_norm(x).casefold() for x in _SPDX + _LEGACY}

# Packages accepted after a manual check. Key: (lower-case name, exact
# version). Value: the reason, including what was checked.

# Entries accepted after a manual check. Key: (lower-case name, exact
# version). Value: the reason, including what was checked.
REVIEWED_PACKAGES: dict[tuple[str, str], str] = {
    ("dompurify", "3.2.6"): (
        "Dual licence, MPL-2.0 or Apache-2.0. Used under Apache-2.0. The "
        "file is loaded unmodified from a CDN, so no MPL file is changed."),
    ("jszip", "3.10.2"): (
        "Dual licence, MIT or GPL-3.0-or-later. Used under MIT. It is "
        "inside the docx browser bundle."),
    ("opener", "1.5.2"): (
        "Dual licence, WTFPL or MIT. Used under MIT. Dev tool of http-server; "
        "it does not ship."),
    ("union", "0.5.0"): (
        "No licence field in package.json. The LICENSE file in the package is "
        "the MIT text (Charlie Robbins and contributors). Dev tool of "
        "http-server; it does not ship."),
}

_WORD = re.compile(r"\(|\)|[^\s()]+")

def _tokenize(text: str) -> list[str]:
    """Split into "(", ")", "AND", "OR" and leaves. AND and OR count only as
    whole uppercase words, so an id such as "Foo-AND" or "Foo-OR" stays one
    leaf. Adjacent non-operator words join into one leaf."""
    tokens: list[str] = []
    for word in _WORD.findall(text):
        if word in ("(", ")", "AND", "OR"):
            tokens.append(word)
        elif tokens and tokens[-1] not in ("(", ")", "AND", "OR"):
            tokens[-1] += " " + word
        else:
            tokens.append(word)
    return tokens
_GPL = re.compile(r"(?<![A-Za-z])A?GPL|GNU General Public|GNU Affero", re.IGNORECASE)
_LGPL_NAMES = re.compile(
    r"GNU\s+(?:Library\s+or\s+)?(?:Lesser|Library)\s+General\s+Public"
    r"|(?:Library\s+or\s+)?Lesser\s+General\s+Public|LGPL[\w.+-]*",
    re.IGNORECASE,
)


class _Bad(ValueError):
    pass


_SPDX_ID = re.compile(r"[A-Za-z0-9.+-]+")


def _leaf(text: str) -> bool:
    """True for an allowed leaf. A leaf that is neither allowed nor shaped like
    a plain SPDX id (spaces, ";", "/", "," inside) is malformed: reject the
    whole declaration, even inside an OR."""
    text = text.strip()
    if text.casefold() in ALLOWED:
        return True
    if not _SPDX_ID.fullmatch(text):
        raise _Bad(f"malformed leaf {text!r}")
    return False


def _or(tokens, pos):
    ok, pos = _and(tokens, pos)
    while pos < len(tokens) and tokens[pos] == "OR":
        right, pos = _and(tokens, pos + 1)
        ok = ok and right
    return ok, pos


def _and(tokens, pos):
    ok, pos = _primary(tokens, pos)
    while pos < len(tokens) and tokens[pos] == "AND":
        right, pos = _primary(tokens, pos + 1)
        ok = ok and right
    return ok, pos


def _primary(tokens, pos):
    if pos >= len(tokens):
        raise _Bad("unexpected end")
    token = tokens[pos]
    if token == "(":
        ok, pos = _or(tokens, pos + 1)
        if pos >= len(tokens) or tokens[pos] != ")":
            raise _Bad("missing )")
        return ok, pos + 1
    if token in (")", "AND", "OR"):
        raise _Bad(f"unexpected {token}")
    return _leaf(token), pos + 1


def accepted(declaration: str) -> bool:
    """True when the declaration meets the allow rule in the module docstring."""
    text = _norm(declaration)
    if not text:
        return False
    if text.casefold() in ALLOWED:  # one known identifier or spelling
        return True
    tokens = _tokenize(text)
    try:
        ok, pos = _or(tokens, 0)
        if pos != len(tokens):
            raise _Bad("trailing tokens")
    except _Bad:
        return False
    return ok




def _declared(comp: dict) -> list[str]:
    out = []
    for entry in comp.get("licenses", []):
        out.append(entry.get("expression") or entry.get("license", {}).get("id") or "")
    return out


def _judge(label: str, name: str, version: str, declared: list[str]) -> list[str]:
    if (name.lower(), version) in REVIEWED_PACKAGES:
        return []
    if not declared or not all(accepted(x) for x in declared):
        return [f"{label}: licence not accepted ({declared or 'none declared'}); "
                "fix it or review it in REVIEWED_PACKAGES"]
    return []


def check_sbom(sbom_path) -> list[str]:
    """Check the hand-written SBOM: format and every licence."""
    try:
        bom = json.loads(Path(sbom_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"SBOM unreadable: {exc}"]
    problems = []
    if bom.get("bomFormat") != "CycloneDX" or bom.get("specVersion") != "1.6":
        problems.append("SBOM is not CycloneDX 1.6")
    for comp in bom.get("components", []):
        name, ver = comp.get("name", ""), comp.get("version", "")
        problems += _judge(f"{name} {ver}", name, ver, _declared(comp))
    return sorted(set(problems))


_URL = re.compile(r"""https://(?:cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com)/[^\s"'<>()\\]+""")
# A script, stylesheet or importScripts call from any other web host.
_OTHER = re.compile(
    r"""(?:<script[^>]*\ssrc|<link[^>]*\shref|importScripts\()\s*=?\s*\(?["'](https?://[^"']+)""")


def page_urls(docs_dir) -> tuple[set[str], list[str]]:
    """CDN URLs used by the pages, and problems for loads from other hosts."""
    urls: set[str] = set()
    problems: list[str] = []
    for page in sorted(Path(docs_dir).glob("*.html")):
        text = page.read_text(encoding="utf-8")
        urls.update(_URL.findall(text))
        for m in _OTHER.finditer(text):
            url = m.group(1)
            if not _URL.match(url) and not re.search(r"<link[^>]*rel=[\"'](?:canonical|alternate)", m.group(0)):
                problems.append(f"{page.name}: loads {url} from a host that is not an allowed CDN")
    return urls, problems


def check_pages(sbom_path, docs_dir) -> list[str]:
    """The CDN URLs in the pages and in the SBOM must be the same set."""
    try:
        bom = json.loads(Path(sbom_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"SBOM unreadable: {exc}"]
    listed = {r["url"] for c in bom.get("components", [])
              for r in c.get("externalReferences", []) if r.get("type") == "distribution"}
    used, problems = page_urls(docs_dir)
    problems += [f"page loads {u}, which is not in the SBOM" for u in sorted(used - listed)]
    problems += [f"SBOM lists {u}, which no page loads" for u in sorted(listed - used)]
    return sorted(set(problems))


def check_lock(lock_path) -> list[str]:
    """Check the licence field of every package-lock.json entry."""
    path = Path(lock_path)
    if not path.exists():
        return []
    try:
        packages = json.loads(path.read_text(encoding="utf-8"))["packages"]
    except (OSError, ValueError, KeyError) as exc:
        return [f"package-lock.json unreadable: {exc}"]
    problems = []
    for key, entry in packages.items():
        if not key:
            continue  # the root project, not a dependency
        name = key.split("node_modules/")[-1]
        declared = entry.get("license")
        if isinstance(declared, list):
            declared = " OR ".join(declared)
        problems += _judge(f"{name} {entry.get('version', '')} (package-lock.json)",
                           name, entry.get("version", ""), [declared] if declared else [])
    return sorted(set(problems))


def main(argv: list[str] | None = None) -> int:
    problems = (check_sbom(ROOT / "sbom" / "vendored.cdx.json")
                + check_pages(ROOT / "sbom" / "vendored.cdx.json", ROOT / "docs")
                + check_lock(ROOT / "package-lock.json"))
    for line in problems:
        print(line)
    if problems:
        print("To review an entry: check its licence, then add (name, version): "
              "note to REVIEWED_PACKAGES in tools/check_licenses.py.")
        return 1
    print("All libraries have accepted licences and match the pages.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
