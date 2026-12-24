"""Tests für „Bitte nachtesten“ mit einem winzigen Git-Verlauf. Start: python -m unittest discover tests"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cases  # noqa: E402
import modnews  # noqa: E402
import retest  # noqa: E402

EVENTS = """country_event = {{
	id = STH_a.1
	title = {}
}}
country_event = {{
	id = STH_b.2
	title = same
}}
"""
LOC = 'l_german:\n STH_b.2.title:0 "{}"\n KEY_X:0 "{}"\n'


def case(cid, status="gemeldet", since="11111111", names=(), files=(), loc=False):
    return cases.Case(cid, status=status, since=since, names={n.lower(): n for n in names}, files=frozenset(files), localisation=loc)


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class Retest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.git("init", "-q")
        cls.commit("11111111", EVENTS.format("old"), LOC.format("alt", "x1"), "a = { b = 1 }\n")
        cls.commit("22222222", EVENTS.format("new"), LOC.format("alt", "x2"), "a = { b = 1 } # Kommentar\n")
        cls.commit("33333333", EVENTS.format("new"), LOC.format("neu", "x2"), "a = { b = 1 } # Kommentar\n")
        cls.repo = modnews.Repo(cls.dir / ".git")

    @classmethod
    def tearDownClass(cls):
        for f in cls.dir.rglob("*"):                      # Git schreibt Objekte schreibgeschützt
            f.chmod(0o777)
        cls.tmp.cleanup()

    @classmethod
    def git(cls, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "core.autocrlf=false", *args], cwd=cls.dir, check=True,
                       capture_output=True)

    @classmethod
    def commit(cls, version, events, loc, common):
        for rel, text in (("events/e.txt", events), ("localisation/german/x_l_german.yml", loc), ("common/c.txt", common)):
            f = cls.dir / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8", newline="\n")
        cls.git("add", "-A")
        cls.git("commit", "-q", "-m", version)

    def check(self, *known):
        return retest.check(self.repo, list(known))

    def test_direct_and_file_only(self):
        hints, now, skipped = self.check(case("a", names=["STH_a.1"], files=["events/e.txt"]), case("b", names=["STH_x.9"], files=["events/e.txt"]),
                                         case("c", names=["a"], files=["events/other.txt"]))
        self.assertEqual((now, skipped, set(hints)), ("33333333", 0, {"a", "b"}))
        self.assertEqual(hints["a"].direct, ["STH_a.1 (events/e.txt)"])
        self.assertEqual((hints["b"].direct, hints["b"].files), ([], ["events/e.txt"]))

    def test_text_of_the_event_counts(self):
        hints, _, _ = self.check(case("a", names=["STH_b.2"], files=["localisation/german/x_l_german.yml"]))
        self.assertEqual(hints["a"].direct, ["STH_b.2.title (localisation/german/x_l_german.yml)"])

    def test_text_corrections_compare_only_their_keys(self):
        hints, _, _ = self.check(case("a", names=["KEY_X"], loc=True), case("b", names=["KEY_Y"], loc=True))
        self.assertEqual(set(hints), {"a"})
        self.assertEqual(self.check(case("a", since="22222222", names=["KEY_X"], loc=True))[0], {})     # seit dem Nachtest gleich

    def test_status_and_version(self):
        same = dict(names=["STH_a.1"], files=["events/e.txt"])
        hints, _, skipped = self.check(case("neu", since="33333333", **same), case("entwurf", status="Entwurf", **same),
                                       case("behoben", status="behoben", **same), case("fremd", since="99999999", **same),
                                       case("leer", since="", **same), case("ok", status="bestätigt", since="1111111", **same))
        self.assertEqual((set(hints), skipped), ({"ok"}, 2))

    def test_answer(self):
        hint = retest.Hint("11111111", "33333333", ["STH_a.1 (events/e.txt)"])
        self.assertIn("`33333333`", retest.answer(hint, True))
        self.assertIn("fixed", retest.answer(hint, True))
        self.assertIn("still there", retest.answer(hint, False))
        self.assertIn("`STH_a.1 (events/e.txt)`", retest.answer(hint, False))


class Files(unittest.TestCase):
    def test_files_of_a_case(self):
        d = {"desc": "STH_a.1", "hits": [{"art": "Event", "key": "STH_a.1", "file": "events/e.txt"}, {"art": "Skript", "key": "x", "file": "common/noise.txt"},
                                         {"art": "Text", "key": "STH_a.1.title", "file": "localisation/german/a.yml"},
                                         {"art": "Text", "key": "other", "file": "localisation/german/b.yml"}],
             "bugreport": {"vars": {"what_where": "Event STH_a.1 (events/e.txt, line 3)"}, "txt": {"cause": "see `common/x/y.txt` line 5"}}}
        self.assertEqual(cases.case_files(d), {"events/e.txt", "localisation/german/a.yml", "common/x/y.txt"})


if __name__ == "__main__":
    unittest.main()
