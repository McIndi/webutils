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
   The load sites are found the same way for HTML and JavaScript files under
   docs (script and other src attributes, link href, importScripts, import,
   fetch, new Worker, ".src =", "url:" and "src:" properties, CSS url and
   @import). A load from another host, from plain http, or from a
   protocol-relative URL fails. Each CDN URL must also carry the name and
   version of its SBOM component (npm@version for jsDelivr and UNPKG, the
   path version for cdnjs).
3. package-lock.json (the Playwright test tools, which do not ship) is
   required, and every entry in it must pass the allow list too.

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
  version) to REVIEWED_PACKAGES with the declared licence, the licence chosen
  and the reason. A new version needs a new entry. A reviewed entry is still
  checked: the declared licence must be a valid expression and equal the
  recorded one, the chosen licence must be allowed (or LGPL, MPL-2.0, CC BY, or
  the one named exception below) and be one of the declared options, and an
  SBOM component must record it as webutils:used-under.
* The only LicenseRef accepted is LicenseRef-Adobe-Core14-AFM, and only
  through its named reviewed entry (Grant's ruling). Every other LicenseRef
  fails, reviewed or not.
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
    "CC0-1.0", "CNRI-Python", "OFL-1.1",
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
# version). Value: the licence as declared, the licence chosen (or the one
# that applies) and the reason, including what was checked.
REVIEWED_PACKAGES: dict[tuple[str, str], dict[str, str]] = {
    ("dompurify", "3.2.6"): {
        "declared": "MPL-2.0 OR Apache-2.0",
        "chosen": "Apache-2.0",
        "reason": "Dual licence, MPL-2.0 or Apache-2.0. Used under "
                  "Apache-2.0. The file is loaded unmodified from a CDN, so "
                  "no MPL file is changed."},
    ("jszip", "3.10.2"): {
        "declared": "MIT OR GPL-3.0-or-later",
        "chosen": "MIT",
        "reason": "Dual licence, MIT or GPL-3.0-or-later. Used under MIT. It "
                  "is inside the docx browser bundle."},
    ("opener", "1.5.2"): {
        "declared": "WTFPL OR MIT",
        "chosen": "MIT",
        "reason": "Dual licence, WTFPL or MIT. Used under MIT. Dev tool of "
                  "http-server; it does not ship."},
    ("union", "0.5.0"): {
        "declared": "none",
        "chosen": "MIT",
        "reason": "No licence field in package.json. The LICENSE file in the "
                  "package is the MIT text (Charlie Robbins and "
                  "contributors). Dev tool of http-server; it does not "
                  "ship."},
    ("adobe core14 afm font metrics", "1997"): {
        "declared": "LicenseRef-Adobe-Core14-AFM",
        "chosen": "LicenseRef-Adobe-Core14-AFM",
        "reason": "Grant's ruling: allowed with a notice. The Adobe Core 14 "
                  "AFM metrics in pdfmake Times.js and Courier.js are not "
                  "covered by the pdfmake MIT licence. The notice in "
                  "THIRD_PARTY_NOTICES.md holds Adobe's licence paragraph "
                  "word for word and the note of changes."},
}

# The only LicenseRef the check accepts, and only through its reviewed entry.
NAMED_EXCEPTIONS = {"LicenseRef-Adobe-Core14-AFM"}
# Reviewed-only classes (policy): LGPL, MPL-2.0 and CC BY may be chosen.
_REVIEW_CLASS = re.compile(r"LGPL-[0-9.]+(?:-only|-or-later)|MPL-2\.0|CC-BY-[0-9.]+")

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


def _parses(text: str) -> bool:
    """True when the text is a well-formed expression (no accept decision)."""
    try:
        _, pos = _or(_tokenize(text), 0)
        return pos == len(_tokenize(text))
    except _Bad:
        return False


def _strip_parens(text: str) -> str:
    text = _norm(text)
    while text.startswith("(") and text.endswith(")") and _parses(text[1:-1]):
        text = _norm(text[1:-1])
    return text


def _options(text: str) -> set[str]:
    return {t.casefold() for t in _tokenize(_strip_parens(text))
            if t not in ("(", ")", "AND", "OR")}


def _judge_reviewed(label: str, entry: dict, declared: list[str],
                    used_under: str | None, need_choice: bool) -> list[str]:
    problems = []
    texts = [d for d in declared if d]
    for d in texts:
        if not _parses(d):
            problems.append(f"{label}: declared licence {d!r} is not a valid expression")
    have = _strip_parens(" ; ".join(texts)) if texts else "none"
    if have != entry["declared"]:
        problems.append(f"{label}: declared licence is {have!r} but the reviewed entry "
                        f"was written for {entry['declared']!r}; review it again")
    chosen = entry["chosen"]
    if not (accepted(chosen) or chosen in NAMED_EXCEPTIONS or _REVIEW_CLASS.fullmatch(chosen)):
        problems.append(f"{label}: chosen licence {chosen!r} is not allowed")
    if texts and chosen.casefold() not in _options(" ; ".join(texts)):
        problems.append(f"{label}: chosen licence {chosen!r} is not one of the declared options")
    if need_choice and used_under != chosen:
        problems.append(f"{label}: the SBOM must record webutils:used-under = {chosen!r} "
                        f"(it has {used_under!r})")
    return problems


def _judge(label: str, name: str, version: str, declared: list[str],
           used_under: str | None = None, need_choice: bool = False) -> list[str]:
    entry = REVIEWED_PACKAGES.get((name.lower(), version))
    if entry:
        return _judge_reviewed(label, entry, declared, used_under, need_choice)
    if not declared or not all(accepted(x) for x in declared):
        return [f"{label}: licence not accepted ({declared or 'none declared'}); "
                "fix it or review it in REVIEWED_PACKAGES"]
    return []


def _prop(comp: dict, name: str) -> str | None:
    for p in comp.get("properties", []):
        if p.get("name") == name:
            return p.get("value")
    return None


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
        problems += _judge(f"{name} {ver}", name, ver, _declared(comp),
                           _prop(comp, "webutils:used-under"), need_choice=True)
    return sorted(set(problems))


_CDN_HOSTS = r"(?:cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com)"
_URL = re.compile(r"""https://""" + _CDN_HOSTS + r"""/[^\s"'`<>()\\]+""")
_LOCATION = r"""(?:https?:)?//[^\s"'`<>()\\]+"""
_Q = r"""\s*\(?\s*[\"'`]\s*(""" + _LOCATION + r""")"""
# One list of load sites, used for every file. Each pattern captures the URL.
_LOAD_SITES = [
    re.compile(r"""\b(?:src|srcset|data|poster)\s*=\s*[\"'`]\s*(""" + _LOCATION + ")", re.I),
    re.compile(r"""<link\b[^>]*?\bhref\s*=\s*[\"'`]\s*(""" + _LOCATION + ")", re.I),
    re.compile(r"""\b(?:importScripts|import|fetch|Worker|SharedWorker|EventSource|WebSocket|sendBeacon)""" + _Q),
    re.compile(r"""\bimport\b[^;\n]*?\bfrom\s*[\"'`]\s*(""" + _LOCATION + ")"),
    re.compile(r"""\.\s*(?:src|href)\s*=\s*[\"'`]\s*(""" + _LOCATION + ")"),
    re.compile(r"""\b(?:url|src|script|stylesheet)\s*:\s*[\"'`]\s*(""" + _LOCATION + ")"),
    re.compile(r"""@import\s+(?:url\()?\s*[\"']?\s*(""" + _LOCATION + ")", re.I),
    re.compile(r"""\burl\(\s*[\"']?\s*(""" + _LOCATION + ")", re.I),
]
_SKIP_LINK_REL = re.compile(r"""rel\s*=\s*[\"'](?:[^\"']*\s)?(?:canonical|alternate|license|author|me)(?:\s[^\"']*)?[\"']""", re.I)
_SOURCE_FILES = ("*.html", "*.js", "*.mjs", "*.css")


def load_sites(text: str) -> list[str]:
    """Every absolute or protocol-relative URL at a load site in the text."""
    found = []
    for pattern in _LOAD_SITES:
        for m in pattern.finditer(text):
            if pattern is _LOAD_SITES[1] and _SKIP_LINK_REL.search(m.group(0)):
                continue
            found.append(m.group(1))
    return found


def page_urls(docs_dir) -> tuple[set[str], list[str]]:
    """CDN URLs used by the files under docs, and problems for loads from
    other hosts, plain http or protocol-relative URLs."""
    urls: set[str] = set()
    problems: list[str] = []
    root = Path(docs_dir)
    files = sorted({f for pat in _SOURCE_FILES for f in root.rglob(pat)})
    for page in files:
        text = page.read_text(encoding="utf-8")
        urls.update(_URL.findall(text))
        for url in load_sites(text):
            if not _URL.match(url):
                problems.append(f"{page.name}: loads {url} from a host or scheme that is "
                                "not an allowed CDN over https")
    return urls, problems


_URL_PARTS = [
    re.compile(r"https://cdn\.jsdelivr\.net/npm/(?P<name>@[^/@]+/[^/@]+|[^/@]+)@(?P<ver>[^/]+)/"),
    re.compile(r"https://unpkg\.com/(?P<name>@[^/@]+/[^/@]+|[^/@]+)@(?P<ver>[^/]+)/"),
    re.compile(r"https://cdnjs\.cloudflare\.com/ajax/libs/(?P<name>[^/]+)/(?P<ver>[^/]+)/"),
]


def url_name_version(url: str) -> tuple[str, str] | None:
    for pattern in _URL_PARTS:
        m = pattern.match(url)
        if m:
            return m.group("name"), m.group("ver")
    return None


def check_pages(sbom_path, docs_dir) -> list[str]:
    """The CDN URLs in the pages and in the SBOM must be the same set, and
    each URL must carry the name and version of its SBOM component."""
    try:
        bom = json.loads(Path(sbom_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"SBOM unreadable: {exc}"]
    listed = set()
    problems: list[str] = []
    for comp in bom.get("components", []):
        for ref in comp.get("externalReferences", []):
            if ref.get("type") != "distribution":
                continue
            url = ref["url"]
            listed.add(url)
            parts = url_name_version(url)
            want = (comp.get("name", "").casefold(), comp.get("version", ""))
            if parts is None:
                problems.append(f"{url}: cannot read a name and a pinned version from this URL")
            elif (parts[0].casefold(), parts[1]) != want:
                problems.append(f"{url}: URL says {parts[0]} {parts[1]} but the SBOM component "
                                f"is {comp.get('name')} {comp.get('version')}")
    used, found = page_urls(docs_dir)
    problems += found
    problems += [f"page loads {u}, which is not in the SBOM" for u in sorted(used - listed)]
    problems += [f"SBOM lists {u}, which no page loads" for u in sorted(listed - used)]
    return sorted(set(problems))


def check_lock(lock_path) -> list[str]:
    """Check the licence field of every package-lock.json entry. The file is
    required: it pins the dev tools whose licences are checked."""
    path = Path(lock_path)
    if not path.exists():
        return ["package-lock.json is missing; it is required"]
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
