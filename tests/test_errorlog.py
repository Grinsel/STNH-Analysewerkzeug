"""Tests für die Auswertung des error.log. Start: python -m unittest discover tests"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cases  # noqa: E402
import errorlog as el  # noqa: E402

LOG = """\
[20:45:51][effect.h:493]: Invalid module slot  file: events/a.txt line: 620
[20:45:52][effect.h:493]: Invalid module slot  file: events/a.txt line: 651
[20:45:53][effect.h:493]: Invalid module slot  file: events/a.txt line: 620
[20:46:06][view.cpp:758]:     Regierung:
    zweite Zeile

[20:50:44][fleet.cpp:2481]: Fleet Pollimin Starfleet is in space; sending home
"""


def entry(text, source="x.cpp:1"):
    return el.Entry(source, text)


class Parse(unittest.TestCase):
    def test_groups_and_counts(self):
        groups = el.parse(LOG)
        self.assertEqual([(g.source, g.count, len(g.entries)) for g in groups],
                         [("effect.h:493", 3, 2), ("view.cpp:758", 1, 1), ("fleet.cpp:2481", 1, 1)])
        self.assertEqual(groups[0].label, "Invalid module slot file: events/a.txt line: …")
        self.assertIn("zweite Zeile", groups[1].entries[0].text)

    def test_empty_and_foreign_text(self):
        self.assertEqual(el.parse(""), [])
        self.assertEqual(el.parse("irgendetwas\nohne Zeitstempel"), [])

    def test_refs(self):
        self.assertEqual(entry("at common/x/a.txt:36 @ y at file: events/b.txt line: 9").refs, [("common/x/a.txt", 36), ("events/b.txt", 9)])
        self.assertEqual(entry('Error in file: "events/b.txt" near line: 12').refs, [("events/b.txt", 12)])
        self.assertEqual(entry("missing gfx\\models\\a.mesh").refs, [("gfx/models/a.mesh", 0)])
        self.assertEqual(entry("nothing here").refs, [])


class Identity(unittest.TestCase):
    def same(self, a, b, sources=("x.cpp:1", "x.cpp:1")):
        return entry(a, sources[0]).id == entry(b, sources[1]).id

    def test_names_numbers_and_lines_do_not_count(self):
        self.assertTrue(self.same("Fleet Pollimin Starfleet is in space", "Fleet 1. Fleet is in space"))
        self.assertTrue(self.same("bad slot file: events/a.txt line: 620", "bad slot file: events/a.txt line: 700", ("x.cpp:1", "x.cpp:9")))

    def test_objects_do_count(self):
        self.assertFalse(self.same("no name for [ship_a]", "no name for [ship_b]"))
        self.assertFalse(self.same("no portrait for 'RANDOMTREK'", "no portrait for 'OTHERTREK'"))
        self.assertFalse(self.same("bad slot file: events/a.txt line: 1", "bad slot file: events/b.txt line: 1"))


class Compare(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / "backup").mkdir()
        self.stands = el.Stands(self.dir / "staende")

    def log(self, name, text, when):
        f = self.dir / name
        f.write_text(text, encoding="utf-8")
        os.utime(f, (when, when))
        return f

    def versions(self, **by_name):
        lv = el.LogVersions(self.dir, "")
        lv.of = lambda p: by_name.get(p.stem, "")
        return lv

    def test_new_and_gone_since_last_version(self):
        self.log("backup/error_1.log", "[10:00:00][a.cpp:1]: old thing_a\n[10:00:00][a.cpp:1]: stays thing_b\n", 1000)
        self.log("backup/error_x.log", "[10:00:00][a.cpp:1]: unknown version\n", 1500)
        now = self.log("error.log", "[10:00:00][a.cpp:7]: stays thing_b\n[10:00:00][a.cpp:7]: fresh thing_c\n", 2000)
        res = el.evaluate(now, self.dir, self.stands, self.versions(error_1="v1", error="v2"))
        self.assertEqual((res.version, res.base), ("v2", "v1"))
        self.assertEqual([e.text for g in res.groups for e in g.entries if res.is_new(e)], ["fresh thing_c"])
        self.assertEqual(res.gone, ["old thing_a"])

    def test_first_version_has_nothing_to_compare(self):
        now = self.log("error.log", "[10:00:00][a.cpp:7]: fresh thing_c\n", 2000)
        res = el.evaluate(now, self.dir, self.stands, self.versions(error="v2"))
        self.assertEqual((res.base, res.gone), ("", []))
        self.assertFalse(res.is_new(res.groups[0].entries[0]))

    def test_old_log_is_not_compared_with_a_newer_version(self):
        old = self.log("backup/error_1.log", "[10:00:00][a.cpp:1]: old thing_a\n", 1000)
        self.log("error.log", "[10:00:00][a.cpp:7]: fresh thing_c\n", 2000)
        self.assertEqual(el.evaluate(old, self.dir, self.stands, self.versions(error_1="v1", error="v2")).base, "")

    def test_logs_of_one_version_add_up_but_scans_replace(self):
        for n in ("a", "b"):
            self.stands.put("log", "v1", {n: n}, 1000, add=True)
            self.stands.put("scan", "v1", {n: n}, 1000, tool="t")
        self.assertEqual(set(self.stands.get("log", "v1")["ids"]), {"a", "b"})
        self.assertEqual(set(self.stands.get("scan", "v1")["ids"]), {"b"})
        self.assertEqual(self.stands.before("scan", "v2", 2000, "anderer Scanner"), {})
        self.assertEqual(self.stands.before("scan", "v2", 2000, "t")["version"], "v1")

    def test_broken_stand_is_ignored(self):
        (self.dir / "staende").mkdir()
        for n, t in (("log_v1.json", "{"), ("log_v0.json", "[]"), ("log_v3.json", '{"version": "v3"}')):
            (self.dir / "staende" / n).write_text(t, encoding="utf-8")
        self.assertEqual(self.stands.before("log", "v2", 9e9), {})
        self.assertEqual(self.stands.get("log", "v1"), {})


class LogCase(unittest.TestCase):
    def test_same_message_counts_as_earlier_case(self):
        e = entry("no name for [ship_a]")
        names = cases.case_names({"log_ids": {"log " + e.id: e.text}})
        found = cases.earlier(names, [cases.Case("2026-12-01_100000", "Alt", "gemeldet", names=names)], "neu")
        self.assertIn("no name for [ship_a]", cases.earlier_text(found))


if __name__ == "__main__":
    unittest.main()
