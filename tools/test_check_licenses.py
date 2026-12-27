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
        cl.REVIEWED_PACKAGES[("fake-lgpl", "1.0")] = {
            "declared": "LGPL-3.0-only", "chosen": "LGPL-3.0-only", "reason": "test"}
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

    def test_lock_list_license(self):
        self.assertEqual(lock_problems("x", "1", license=["MIT", "ISC"]), [])

    def test_real_files_pass(self):
        self.assertEqual(cl.check_lock(ROOT / "package-lock.json"), [])
        self.assertEqual(cl.check_sbom(ROOT / "sbom" / "vendored.cdx.json"), [])


def review(name, version, declared, chosen, reason="test"):
    cl.REVIEWED_PACKAGES[(name, version)] = {"declared": declared, "chosen": chosen, "reason": reason}


class ReviewedEntriesAreStillChecked(unittest.TestCase):
    def setUp(self):
        self._saved = dict(cl.REVIEWED_PACKAGES)

    def tearDown(self):
        cl.REVIEWED_PACKAGES.clear()
        cl.REVIEWED_PACKAGES.update(self._saved)

    def test_changed_declared_licence_needs_a_new_review(self):
        review("dual", "1.0", "MIT OR GPL-3.0-only", "MIT")
        self.assertEqual(lock_problems("dual", "1.0", license="MIT OR GPL-3.0-only"), [])
        self.assertEqual(lock_problems("dual", "1.0", license="(MIT OR GPL-3.0-only)"), [])
        self.assertTrue(lock_problems("dual", "1.0", license="MIT OR GPL-2.0-only"))

    def test_malformed_declared_expression_fails_even_if_reviewed(self):
        review("bad", "1.0", "MIT OR (", "MIT")
        out = lock_problems("bad", "1.0", license="MIT OR (")
        self.assertTrue(any("not a valid expression" in p for p in out), out)

    def test_chosen_licence_must_be_allowed(self):
        review("g", "1.0", "GPL-3.0-only OR MIT", "GPL-3.0-only")
        out = lock_problems("g", "1.0", license="GPL-3.0-only OR MIT")
        self.assertTrue(any("not allowed" in p for p in out), out)

    def test_chosen_licence_must_be_a_declared_option(self):
        review("c", "1.0", "GPL-3.0-only OR MIT", "Apache-2.0")
        out = lock_problems("c", "1.0", license="GPL-3.0-only OR MIT")
        self.assertTrue(any("not one of the declared options" in p for p in out), out)

    def test_no_declaration_needs_a_recorded_choice(self):
        review("none", "1.0", "none", "MIT")
        self.assertEqual(lock_problems("none", "1.0"), [])
        self.assertTrue(lock_problems("none", "1.0", license="Apache-2.0"))

    def test_sbom_component_must_record_the_choice(self):
        review("dual", "1.0", "MIT OR GPL-3.0-only", "MIT")
        base = {"name": "dual", "version": "1.0", "licenses": [{"expression": "MIT OR GPL-3.0-only"}]}
        self.assertTrue(cl._judge("x", "dual", "1.0", ["MIT OR GPL-3.0-only"], None, need_choice=True))
        self.assertTrue(cl._judge("x", "dual", "1.0", ["MIT OR GPL-3.0-only"], "GPL-3.0-only", need_choice=True))
        self.assertEqual(cl._judge("x", "dual", "1.0", ["MIT OR GPL-3.0-only"], "MIT", need_choice=True), [])
        self.assertEqual(cl._prop({"properties": [{"name": "k", "value": "v"}]}, "k"), "v")
        del base

    def test_real_dual_licences_record_their_choice(self):
        bom = json.loads((ROOT / "sbom" / "vendored.cdx.json").read_text(encoding="utf-8"))
        used = {c["name"]: cl._prop(c, "webutils:used-under") for c in bom["components"]}
        self.assertEqual(used["dompurify"], "Apache-2.0")
        self.assertEqual(used["jszip"], "MIT")


class LicenseRef(unittest.TestCase):
    def setUp(self):
        self._saved = dict(cl.REVIEWED_PACKAGES)

    def tearDown(self):
        cl.REVIEWED_PACKAGES.clear()
        cl.REVIEWED_PACKAGES.update(self._saved)

    def test_other_licenseref_fails(self):
        for ref in ("LicenseRef-commercial", "LicenseRef-Adobe-Core14-AFM-2", "LicenseRef-adobe-core14-afm-x"):
            self.assertTrue(lock_problems("x", "1", license=ref), ref)

    def test_licenseref_fails_even_with_a_reviewed_entry(self):
        review("x", "1", "LicenseRef-other", "LicenseRef-other")
        out = lock_problems("x", "1", license="LicenseRef-other")
        self.assertTrue(any("not allowed" in p for p in out), out)

    def test_adobe_ref_passes_only_through_its_named_entry(self):
        key = ("adobe core14 afm font metrics", "1997")
        self.assertIn(key, cl.REVIEWED_PACKAGES)
        self.assertIn("Grant", cl.REVIEWED_PACKAGES[key]["reason"])
        ref = "LicenseRef-Adobe-Core14-AFM"
        self.assertEqual(lock_problems(*key, license=ref), [])
        # same ref under another name or version has no entry, so it fails
        self.assertTrue(lock_problems("adobe core14 afm font metrics", "1998", license=ref))
        self.assertTrue(lock_problems("other-font-data", "1997", license=ref))

    def test_real_sbom_lists_the_adobe_data_on_its_own(self):
        bom = json.loads((ROOT / "sbom" / "vendored.cdx.json").read_text(encoding="utf-8"))
        comp = next(c for c in bom["components"] if c["name"].startswith("Adobe Core14"))
        self.assertEqual(cl._declared(comp), ["LicenseRef-Adobe-Core14-AFM"])
        pdfmake = next(c for c in bom["components"] if c["name"] == "pdfmake")
        self.assertEqual(cl._declared(pdfmake), ["MIT"])


class Lock(unittest.TestCase):
    def test_missing_lock_fails(self):
        out = cl.check_lock(ROOT / "no-such-lock.json")
        self.assertTrue(any("missing" in p for p in out), out)


class Pages(unittest.TestCase):
    def _run(self, html, sbom_urls, lic="MIT", name="x", version="1.0.0", extra_files=None):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "docs").mkdir()
            (tmp / "docs" / "a.html").write_text(html, encoding="utf-8")
            for fname, text in (extra_files or {}).items():
                (tmp / "docs" / fname).write_text(text, encoding="utf-8")
            comp = {"name": name, "version": version, "licenses": [{"license": {"id": lic}}],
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
        self.assertTrue(any("not in the SBOM" in p for p in pages), pages)
        self.assertTrue(any("no page loads" in p for p in pages), pages)

    def test_unused_sbom_entry_fails(self):
        pages, _ = self._run("<p>none</p>", [CDN])
        self.assertTrue(any("no page loads" in p for p in pages), pages)

    def test_import_scripts_counts(self):
        pages, _ = self._run(f'<script>importScripts("{CDN}");</script>', [CDN])
        self.assertEqual(pages, [])

    def test_javascript_files_are_scanned(self):
        pages, _ = self._run("<p></p>", [CDN], extra_files={"app.js": f'loader.src = "{CDN}";'})
        self.assertEqual(pages, [])
        pages, _ = self._run("<p></p>", [], extra_files={"app.js": f'loader.src = "{CDN}";'})
        self.assertTrue(any("not in the SBOM" in p for p in pages), pages)

    def test_other_host_fails_at_every_kind_of_load_site(self):
        bad = "https://evil.example/x.js"
        for html in (f'<script src="{bad}"></script>',
                     '<link rel="stylesheet" href="https://fonts.example/x.css">',
                     '<link rel="preload" href="https://fonts.example/x.woff2" as="font">',
                     f'<script>importScripts("{bad}")</script>',
                     f'<script>const s = {{ url: "{bad}", integrity: "x" }};</script>',
                     f'<script>el.src = "{bad}";</script>',
                     f'<script>import("{bad}");</script>',
                     f'<script>import x from "{bad}";</script>',
                     f'<script>fetch(`{bad}`);</script>',
                     f'<script>new Worker("{bad}");</script>',
                     f'<img src="{bad}">',
                     f'<style>@import url({bad});</style>',
                     f'<style>a {{ background: url("{bad}"); }}</style>'):
            pages, _ = self._run(html, [])
            self.assertTrue(any("not an allowed CDN" in p for p in pages), (html, pages))

    def test_plain_http_and_protocol_relative_cdn_fail(self):
        for url in ("http://cdn.jsdelivr.net/npm/x@1.0.0/x.js", "//cdn.jsdelivr.net/npm/x@1.0.0/x.js"):
            pages, _ = self._run(f'<script src="{url}"></script>', [])
            self.assertTrue(any("not an allowed CDN over https" in p for p in pages), (url, pages))

    def test_bad_load_in_a_js_file_fails(self):
        pages, _ = self._run("<p></p>", [], extra_files={"w.js": 'importScripts("https://evil.example/w.js")'})
        self.assertTrue(any("w.js" in p and "not an allowed CDN" in p for p in pages), pages)

    def test_plain_links_are_fine(self):
        pages, _ = self._run('<a href="https://github.com/McIndi/webutils">x</a>'
                             '<link rel="canonical" href="https://example.com/">', [])
        self.assertEqual(pages, [])

    def test_url_version_must_match_the_component(self):
        pages, _ = self._run(f'<script src="{CDN}"></script>', [CDN], version="2.0.0")
        self.assertTrue(any("URL says x 1.0.0" in p for p in pages), pages)

    def test_url_name_must_match_the_component(self):
        pages, _ = self._run(f'<script src="{CDN}"></script>', [CDN], name="y")
        self.assertTrue(any("URL says x 1.0.0" in p for p in pages), pages)

    def test_unpinned_url_fails(self):
        url = "https://cdn.jsdelivr.net/npm/x/x.js"
        pages, _ = self._run(f'<script src="{url}"></script>', [url])
        self.assertTrue(any("pinned version" in p for p in pages), pages)

    def test_unpkg_and_cdnjs_versions_are_read(self):
        self.assertEqual(cl.url_name_version("https://unpkg.com/docx@9.11.0/dist/i.js"), ("docx", "9.11.0"))
        self.assertEqual(cl.url_name_version("https://cdnjs.cloudflare.com/ajax/libs/codemirror/6.65.7/a.js"),
                         ("codemirror", "6.65.7"))
        self.assertEqual(cl.url_name_version("https://cdn.jsdelivr.net/npm/@a/b@1.2.3/x.js"), ("@a/b", "1.2.3"))

    def test_blocked_sbom_licence_fails(self):
        _, sbom = self._run("", [], lic="GPL-3.0-only")
        self.assertTrue(sbom)

    def test_real_pages_match_real_sbom(self):
        self.assertEqual(cl.check_pages(ROOT / "sbom" / "vendored.cdx.json", ROOT / "docs"), [])
        urls, problems = cl.page_urls(ROOT / "docs")
        self.assertTrue(urls and not problems, problems)


if __name__ == "__main__":
    unittest.main()
