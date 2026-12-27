#!/usr/bin/env bash
# Build the SBOM bundle into sbom/dist/. Run from the repository root:
#
#     bash tools/build_sbom.sh
#
# Needs Python 3.10 or newer and nothing else. WebUtils loads its libraries
# from a CDN, so the SBOM is the hand-written sbom/vendored.cdx.json. The
# script runs the licence and notices checks first and stops if either fails.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$root/sbom/dist"
rm -rf "$out"
mkdir -p "$out"

python "$root/tools/check_licenses.py"
python "$root/tools/notices.py" --check

cp "$root/sbom/vendored.cdx.json" "$out/webutils.cdx.json"
cp "$root/LICENSE" "$root/THIRD_PARTY_NOTICES.md" "$out/"
# A release asset must be a file, so the licence texts travel in one archive.
python - "$root/sbom/licenses" "$out/webutils-licences.zip" <<'PY'
import sys, zipfile
from pathlib import Path
src, dest = Path(sys.argv[1]), sys.argv[2]
with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(src.iterdir()):
        z.write(f, f"licenses/{f.name}")
PY
ls -l "$out"
