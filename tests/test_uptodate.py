"""„Noch aktuell?“ (uptodate.py). Start: python -m unittest discover tests"""
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import planlists  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
import uptodate as up  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_sides import commit, fill, git  # noqa: E402


def report(no: int, title: str, version: str = "aaaa1111", **more) -> dict:
    return {"number": no, "kind": "bug", "title": title, "mod_version": version, "edition": "beta", "tags": ["Bug", "Event"], "summary": "", "problem": "", "closed": ""} | more


def version(root: Path, v: str) -> Path:
    (root / "interface").mkdir(exist_ok=True)
    (root / "interface" / "frontend.gui").write_text(f'name = "stnh_version" text = "{v}"', encoding="utf-8")
    return root


class Compare(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        old = version(fill(self.d / "alt", "one", {"events/z.txt": "country_event = {\n\tid = STH_z.9\n}\n"}), "aaaa1111")
        new = version(fill(self.d / "neu", "two", {"events/z.txt": "country_event = {\n\tid = STH_z.9\n}\n"}), "bbbb2222")
        shop = version(fill(self.d / "shop", "null"), "cccc3333")
        self.rows = [{"path": str(p), "name": p.name, "kind": k} for p, k in ((old, "beta"), (new, "dev"), (shop, "public"))]
        self.sources = {s.name: s for s in sides.look(sides.found({"mods": self.rows}))}

    def at(self, name):
        return self.sources[name], sides.Stand("", "", self.sources[name].version())

    def ask(self, *rows, mine="neu", instead=None):
        return {x.no: x for x in up.Judge(list(self.sources.values()), self.at(mine), self.at(instead) if instead else None).many(list(rows))}

    def test_the_four_answers(self):
        got = self.ask(report(1, "STH_a.1 is broken"), report(2, "STH_z.9 is broken"), report(3, "Something looks odd"), report(4, "STH_a.1 again", "dddd4444"), report(5, "STH_gone.7 is missing"))
        self.assertEqual({n: x.state for n, x in got.items()}, {1: up.CHANGED, 2: up.SAME, 3: up.NONE, 4: up.AWAY, 5: up.NONE})      # was es nirgends gibt, ist nicht „unverändert“
        self.assertEqual([c.name for c in got[1].hits], ["STH_a.1"])
        self.assertIn("nicht behoben", got[1].said())
        self.assertIn("wahrscheinlich noch da", got[2].said())
        self.assertIn("lohnt sich", got[2].said())
        self.assertIn("nicht auf diesem PC", got[4].said())

    def test_another_version_instead_is_said_clearly(self):
        x = self.ask(report(4, "STH_a.1 again", "dddd4444"), instead="shop")[4]
        self.assertEqual((x.state, x.instead), (up.CHANGED, "Workshop cccc3333"))
        self.assertTrue(x.said().startswith("Achtung"))
        self.assertIn("dddd4444", x.said())

    def test_each_pair_is_read_once(self):
        with mock.patch.object(up.modnews, "between", side_effect=up.modnews.between) as between:
            self.ask(*(report(n, "STH_a.1") for n in range(1, 30)))
        self.assertEqual(between.call_count, 1)
        self.assertEqual(len(self.ask(report(1, "STH_a.1"), mine="alt")[1].hits), 0)          # genau die gemeldete Fassung

    @unittest.skipUnless(shutil.which("git"), "git fehlt")
    def test_the_reported_version_is_in_the_history(self):
        d = self.d / "verlauf"
        d.mkdir()
        git(d, "init", "-q", "-b", "main")
        for v, text in (("eeee5555", "one"), ("ffff6666", "two")):
            version(fill(d, text), v)
            commit(d, v)
        self.rows.append({"path": str(d), "name": "verlauf", "kind": "beta"})
        self.sources = {s.name: s for s in sides.look(sides.found({"mods": self.rows}))}
        x = self.ask(report(1, "STH_a.1", "eeee5555 (beta)"), mine="verlauf")[1]
        self.assertEqual((x.state, x.instead), (up.CHANGED, ""))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(role.keep, {})
        self.d = Path(self.app.CASES).parent / "neue"
        old, new = (version(fill(self.d / n, t, {"events/z.txt": "country_event = {\n\tid = STH_z.9\n}\n"}), v) for n, t, v in (("alt", "one", "aaaa1111"), ("SecretDevRepo", "two", "bbbb2222")))
        self.app.cfg.update(mod_beta="", mod_public="", dev_root="", release_root="", edition_of={}, mods=[{"path": str(old), "name": "alt", "kind": "beta"}, {"path": str(new), "name": "meine", "kind": "dev"}],
                            uptodate={"mine": sides.locate.key(new), "instead": ""})
        self.rows = [report(1, "STH_a.1 is broken"), report(2, "STH_z.9 is odd"), report(3, "Nothing named"), report(4, "STH_a.1 old", closed="2026-01-01"), report(5, "Idea", kind="suggestion")]

    def open(self, numbers=None):
        w = up.Window(self.app, numbers=numbers, get=lambda: (self.rows, ""))
        self.until(lambda: not w.busy)
        return w

    def until(self, done):
        end = time.time() + 20
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())
        self.app.update()

    def test_all_open_ones_without_any_case_of_your_own(self):
        w, app = self.open(), self.app
        self.assertEqual(w.tree.get_children(), ("1", "2", "3"))
        self.assertEqual(app.known_cases, [])
        w.btn.invoke()
        self.until(lambda: len(w.results) == 3 and not w.busy)
        self.assertEqual({i: w.tree.set(i, "state") for i in w.tree.get_children()}, {"1": "1 Stelle geändert", "2": "unverändert", "3": "nicht vergleichbar"})
        w.tree.selection_set("1")
        app.update()
        self.assertEqual(w.lbl_sum.cget("text"), "3 Berichte: 1 geändert, 1 unverändert, 1 nicht vergleichbar.")
        self.assertIn("STH_a.1", w.txt.get("1.0", "end"))
        self.assertIn("+", w.txt.get("1.0", "end"))
        w.tree.selection_set("1", "2")
        app.update()
        w.btn_plan.invoke()
        points = app._testplan.plan.points
        self.assertEqual([(p["title"], p["steps"], p["expect"]) for p in points], [("#1 STH_a.1 is broken", "", ""), ("#2 STH_z.9 is odd", "", "")])
        plan = (app.CASES.parent / "testplan.json").read_text(encoding="utf-8")
        log = "".join(line for _, line in app.activity.since(0)[0])
        for word in ("SecretDevRepo", "bbbb2222", "two"):                                      # aus dem Entwicklungsstand kommt nichts hinaus
            self.assertNotIn(word, plan)
            self.assertNotIn(word, log)
        w.btn_plan.invoke()
        self.assertEqual(len(app._testplan.plan.points), 2)
        self.assertEqual(app._testplan.plan.lists[0]["kind"], planlists.OWN)
        w.close()

    def test_changed_ones_first_and_a_closer_look(self):
        self.rows = [report(1, "Nothing named"), report(2, "STH_z.9 is odd"), report(3, "STH_a.1 is broken"), report(4, "STH_a.1 again")]
        w = self.open()
        w.btn.invoke()
        self.until(lambda: len(w.results) == 4 and not w.busy)
        self.assertEqual(w.tree.get_children(), ("4", "3", "2", "1"))
        w.tree.selection_set("3")
        self.app.update()
        with mock.patch.object(self.app, "compare_at") as asked:
            w.btn_near.invoke()
        self.assertEqual((asked.call_args.kwargs["no"], asked.call_args.kwargs["version"]), (3, "aaaa1111"))
        w.close()

    def test_a_new_beta_offers_it_once(self):
        app = self.app
        app.repo.links = {"x": {"no": 1, "title": "a", "names": [], "status": "gemeldet", "kind": "bug"}}
        self.assertEqual(up.all_label(app.cfg), up.ALL)
        with mock.patch("gui.read_beta_version", return_value="cafe1234 (beta)"):
            app.check_mod_version()
            self.assertTrue(app.note_beta)
            text = next(w for w in app.note_beta.winfo_children() if w.winfo_class() == "TLabel").cget("text")
            self.assertIn("Neue Beta cafe1234 ist da", text)
            app.set_mode("anfaenger")
            self.assertFalse(app.note_beta)
            app.set_mode("experte")
            self.assertTrue(app.note_beta)
            app.away_offer()
            app.check_mod_version()
            self.assertFalse(app.note_beta)                                                      # für diese Fassung nicht noch einmal

    def test_one_report_starts_by_itself(self):
        w = self.open([1])
        self.until(lambda: w.results and not w.busy)
        self.assertEqual((w.tree.get_children(), w.one().state), (("1",), up.CHANGED))
        w.close()

    def test_nothing_entered_yet(self):
        self.app.cfg.update(mods=[], mod_root="")
        w = self.open()
        self.assertIn("keine Fassung eingetragen", w.lbl.cget("text"))
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        w.close()


if __name__ == "__main__":
    unittest.main()
