"""Stimmt die Anleitung für KIs noch (FAELLE_FUER_KI.md)? Start: python -m unittest discover tests"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import cases  # noqa: E402
import report as rp  # noqa: E402
from appcase import AppCase  # noqa: E402

GUIDE = (ROOT / "FAELLE_FUER_KI.md").read_text(encoding="utf-8")
EXAMPLE = json.loads(re.search(r"```json\n(.*?)```", GUIDE, re.S).group(1))


class Guide(unittest.TestCase):
    def test_every_status_is_named_and_the_example_is_a_draft(self):
        self.assertEqual(EXAMPLE["status"], cases.STATUS[0])
        self.assertEqual([s for s in cases.STATUS if s not in GUIDE], [])

    def test_names_of_files_are_like_the_tool_makes_them(self):
        name = re.search(r"`(\d{4}-\d\d-\d\d_\d{6})\.json`", GUIDE).group(1)
        with tempfile.TemporaryDirectory() as d:
            self.assertRegex(cases.new_id(Path(d)), "^" + re.sub(r"\d", r"\\d", name) + "$")

    def test_editions_exist(self):
        self.assertIn(EXAMPLE["bugreport"]["edition"], rp.EDITIONS)
        self.assertTrue(all(f"`{e}`" in GUIDE for e in rp.EDITIONS))


class InTheTool(AppCase):
    def test_example_opens_and_saves_without_loss(self):
        app = self.app
        self.assertEqual([k for k in re.findall(r"`(\w+)`", re.search(r"^\| `bugreport\.vars\.…`.*$", GUIDE, re.M).group(0)) if k not in app.report_page.vars], [])
        app.main.select(app.page_bug)
        app.update()
        app.CASES.mkdir(exist_ok=True)
        f = app.CASES / "2026-12-26_143005.json"
        f.write_text(json.dumps(EXAMPLE, ensure_ascii=False), encoding="utf-8")      # während das Werkzeug offen ist
        app.main.select(app.page_cases)
        app.update()
        self.assertIn(f.stem, app.cases_page.tree.get_children())
        app.open_case_file(f)
        app.save_case()
        got = json.loads(f.read_text(encoding="utf-8"))
        for k in ("title", "desc", "status", "terms", "images"):
            self.assertEqual(got[k], EXAMPLE[k], k)
        self.assertEqual(got["bugreport"]["edition"], "beta")
        for k, v in EXAMPLE["bugreport"]["vars"].items():
            self.assertEqual(got["bugreport"]["vars"][k], v, k)

    def test_half_written_file_is_no_trouble(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        (app.CASES / "2026-12-26_143006.json").write_text('{"when": "2026', encoding="utf-8")
        app.refresh_cases()
        app.cases_page.fill()
        self.assertEqual(app.cases_page.tree.get_children(), ())


if __name__ == "__main__":
    unittest.main()
