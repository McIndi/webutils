"""Tests for tools/notices.py and tools/check_notices_open.py. Run:
python -m unittest discover -s tools -p "test_*.py"
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_notices_open as co  # noqa: E402
import notices as nt  # noqa: E402

BOM = {"components": [{"name": "x", "version": "1", "licenses": [{"license": {"id": "MIT"}}],
                       "properties": [{"name": "webutils:licence-file", "value": "x.txt"}]}]}


class Table(unittest.TestCase):
    def run_check(self, text, bom=BOM):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "N.md"
            path.write_text(text, encoding="utf-8")
            sbom = Path(tmp) / "v.json"
            sbom.write_text(__import__("json").dumps(bom), encoding="utf-8")
            with mock.patch.object(nt, "NOTICES", path), mock.patch.object(nt, "VENDORED", sbom):
                return nt.check()

    def test_matching_table_passes_except_missing_licence_file(self):
        out = self.run_check("intro\n" + nt.block(BOM) + "\n")
        self.assertEqual(len(out), 1)
        self.assertIn("x.txt", out[0])

    def test_stale_table_fails(self):
        stale = {"components": BOM["components"] + [dict(BOM["components"][0], name="y")]}
        out = self.run_check(nt.block(BOM), stale)
        self.assertTrue(any("out of date" in p for p in out), out)

    def test_missing_block_fails(self):
        self.assertTrue(self.run_check("no block here"))

    def test_component_without_licence_file_fails(self):
        bom = {"components": [{"name": "z", "version": "1", "licenses": [{"license": {"id": "MIT"}}]}]}
        out = self.run_check(nt.block(bom), bom)
        self.assertTrue(any("no webutils:licence-file" in p for p in out), out)

    def test_real_notices_match(self):
        self.assertEqual(nt.check(), [])


class OpenItems(unittest.TestCase):
    def test_open_lines_found(self):
        found = co.open_items("a\n* OPEN: thing\nb\nreopen: no\n")
        self.assertEqual([n for n, _ in found], [2])

    def test_clean_text(self):
        self.assertEqual(co.open_items("nothing here"), [])


if __name__ == "__main__":
    unittest.main()
