"""Tests for tools/check_licenses.py. Run: python -m unittest discover -s tools -p "test_*.py"

Fake data only. Nothing is installed or downloaded.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_licenses as cl  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CDN = "https://cdn.jsdelivr.net/npm/x@1.0.0/x.js"


def lock_problems(name, version, **fields):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "package-lock.json"
        path.write_text(json.dumps({"packages": {"": {}, f"node_modules/{name}": {"version": version, **fields}}}))
        return cl.check_lock(path)


class AllowList(unittest.TestCase):
    def test_permissive_passes(self):
        for lic in ("MIT", "BSD-3-Clause", "Apache-2.0", "ISC", "ZPL-2.1", "BSD-3-Clause AND TCL",
                    "BlueOak-1.0.0", "OLDAP-2.8", "Apache-2.0 OR BSD-3-Clause", "MIT AND (ISC OR Zlib)",
                    "MIT AND Zlib"):
            self.assertEqual(lock_problems("ok", "1", license=lic), [], lic)

    def test_blocked_fail(self):
        for lic in ("GPL-3.0-only", "AGPL-3.0-or-later", "SSPL-1.0", "EUPL-1.2", "CC-BY-SA-4.0",
                    "CC-BY-NC-4.0", "CC-BY-ND-4.0", "LicenseRef-commercial", "MIT AND GPL-2.0-only",
                    "MIT/GPL", "MIT, ISC", "(MIT", "MIT OR", "MIT WITH Exception"):
            self.assertTrue(lock_problems("bad", "1", license=lic), lic)

    def test_lgpl_and_mpl_need_review(self):
        for lic in ("LGPL-3.0-only", "LGPL-2.1-or-later", "MPL-2.0"):
            self.assertTrue(lock_problems("x", "1", license=lic), lic)

    def test_no_licence_fails(self):
        self.assertTrue(lock_problems("nolic", "1"))
        self.assertTrue(lock_problems("nolic", "1", license="UNKNOWN"))

    def test_operator_words_need_uppercase_and_spaces(self):
        self.assertTrue(lock_problems("x", "1", license="MIT or GPL-3.0-only"))
        self.assertTrue(lock_problems("x", "1", license="Foo-AND"))

    def test_review_is_by_exact_version(self):
        cl.REVIEWED_PACKAGES[("fake-lgpl", "1.0")] = "test"
        try:
            self.assertEqual(lock_problems("fake-lgpl", "1.0", license="LGPL-3.0-only"), [])
            self.assertTrue(lock_problems("fake-lgpl", "1.1", license="LGPL-3.0-only"))
        finally:
            del cl.REVIEWED_PACKAGES[("fake-lgpl", "1.0")]

    def test_dual_licence_with_disallowed_side_needs_review(self):
        self.assertTrue(lock_problems("dual", "1.0", license="MIT OR GPL-3.0-or-later"))
        for key in (("dompurify", "3.2.6"), ("jszip", "3.10.2")):
            self.assertIn(key, cl.REVIEWED_PACKAGES)
            self.assertNotIn((key[0], "0.0.1"), cl.REVIEWED_PACKAGES)

    def test_lock_list_license_and_missing_lock(self):
        self.assertEqual(lock_problems("x", "1", license=["MIT", "ISC"]), [])
        self.assertEqual(cl.check_lock(ROOT / "no-such-lock.json"), [])

    def test_real_files_pass(self):
        self.assertEqual(cl.check_lock(ROOT / "package-lock.json"), [])
        self.assertEqual(cl.check_sbom(ROOT / "sbom" / "vendored.cdx.json"), [])


class Pages(unittest.TestCase):
    def _run(self, html, sbom_urls, lic="MIT"):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "docs").mkdir()
            (tmp / "docs" / "a.html").write_text(html, encoding="utf-8")
            comp = {"name": "x", "version": "1.0.0", "licenses": [{"license": {"id": lic}}],
                    "externalReferences": [{"type": "distribution", "url": u} for u in sbom_urls]}
            bom = {"bomFormat": "CycloneDX", "specVersion": "1.6", "components": [comp]}
            (tmp / "v.json").write_text(json.dumps(bom), encoding="utf-8")
            return (cl.check_pages(tmp / "v.json", tmp / "docs"), cl.check_sbom(tmp / "v.json"))

    def test_match_passes(self):
        pages, sbom = self._run(f'<script src="{CDN}"></script>', [CDN])
        self.assertEqual((pages, sbom), ([], []))

    def test_new_library_in_page_fails(self):
        pages, _ = self._run(f'<script src="{CDN}"></script>', [])
        self.assertTrue(any("not in the SBOM" in p for p in pages), pages)

    def test_version_change_fails_both_ways(self):
        pages, _ = self._run('<script src="https://cdn.jsdelivr.net/npm/x@2.0.0/x.js"></script>', [CDN])
        self.assertEqual(len(pages), 2, pages)

    def test_unused_sbom_entry_fails(self):
        pages, _ = self._run("<p>none</p>", [CDN])
        self.assertTrue(any("no page loads" in p for p in pages), pages)

    def test_import_scripts_counts(self):
        pages, _ = self._run(f'<script>importScripts("{CDN}");</script>', [CDN])
        self.assertEqual(pages, [])

    def test_other_host_fails(self):
        for html in ('<script src="https://evil.example/x.js"></script>',
                     '<link rel="stylesheet" href="https://fonts.example/x.css">',
                     '<script>importScripts("https://evil.example/x.js")</script>'):
            pages, _ = self._run(html, [])
            self.assertTrue(any("not an allowed CDN" in p for p in pages), (html, pages))

    def test_plain_links_are_fine(self):
        pages, _ = self._run('<a href="https://github.com/McIndi/webutils">x</a>', [])
        self.assertEqual(pages, [])

    def test_blocked_sbom_licence_fails(self):
        _, sbom = self._run("", [], lic="GPL-3.0-only")
        self.assertTrue(sbom)

    def test_real_pages_match_real_sbom(self):
        self.assertEqual(cl.check_pages(ROOT / "sbom" / "vendored.cdx.json", ROOT / "docs"), [])


if __name__ == "__main__":
    unittest.main()
