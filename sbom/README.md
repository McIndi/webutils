# Software bill of materials

WebUtils is static HTML. Some apps load libraries from a CDN when the page
opens, and nothing is copied into this repository. So the SBOM is one
hand-written CycloneDX 1.6 file.

| File | Use |
| --- | --- |
| `vendored.cdx.json` | One entry per library the pages load, plus the libraries bundled inside them. Committed. |
| `licenses/` | The licence text for each entry. |
| `dist/` | Build output: `webutils.cdx.json`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `webutils-licences.zip`. Not committed. |

The dev tools in `package-lock.json` (Playwright and `http-server`) do not
ship, so they are not in the SBOM. The licence check still reads them.

## Build and check

    bash tools/build_sbom.sh
    python tools/check_licenses.py
    python tools/notices.py --check
    python -m unittest discover -s tools -p "test_*.py"

CI runs these on every push and pull request and keeps `sbom/dist/` as the
`sbom` artifact. It also runs `python tools/check_notices_open.py`: on a
branch it only reports OPEN lines in the notices; on a `v*` tag it fails, so
a release cannot go out while any remain. The repo has no releases yet. When it does, attach the four
`sbom/dist/` files to each release, as the licence policy asks.

## What the check does

* Allows MIT, MIT-0, BSD-2/3-Clause, ISC, Zlib, 0BSD, Unlicense, CC0-1.0,
  Apache-2.0, PSF, HPND, ZPL-2.1, TCL, BlueOak-1.0.0 and OLDAP-2.8, alone or
  in an SPDX expression where every AND operand and OR option is allowed.
* Rejects GPL, AGPL, SSPL, EUPL, CC BY-SA/NC/ND, LicenseRef-*, WITH
  exceptions, malformed expressions and a missing licence.
* Needs a `REVIEWED_PACKAGES` entry for an exact name and version when the
  licence is LGPL, MPL-2.0, CC BY, or a dual licence with a disallowed side.
  The entry records the declared licence, the licence chosen and the reason.
  It is still checked: the declared licence must be a valid expression and
  match the entry, the choice must be allowed and be a declared option, and
  the SBOM component must carry it as `webutils:used-under`.
* Rejects every `LicenseRef-*`, with one named exception:
  `LicenseRef-Adobe-Core14-AFM` through its reviewed entry (Grant's ruling).
* Requires `package-lock.json`.
* Fails when a page loads a CDN URL that is not in the SBOM, when the SBOM
  lists a URL no page loads, when a CDN URL's name or version differs from its
  SBOM component, or when any HTML, JavaScript or CSS file under `docs` loads
  something from another host, over plain http, or by a protocol-relative URL.

## When you change a library

1. Change the URL in the page.
2. Update the component in `vendored.cdx.json` (version, licence, URLs,
   licence file) and add the licence text to `licenses/`.
3. Run `python tools/check_licenses.py`. Add a `REVIEWED_PACKAGES` entry, with
   the reason, if it asks.
4. Run `python tools/notices.py --write`, then `--check`.
