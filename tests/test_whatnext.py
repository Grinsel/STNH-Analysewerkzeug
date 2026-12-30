"""Vergleich der Mod-Versionen: was zuerst testen, wann zuletzt geändert, wo fehlt ein Text (whatnext.py). Start: python -m unittest discover tests"""
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
import whatnext as wn  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_sides import commit, fill, git  # noqa: E402

BUILDING = "{} = {{\n\tcost = 7\n}}\n"
EVENT = 'country_event = {\n\tid = STH_new.1\n\ttitle = STH_new.1.name\n\tdesc = "STH_new.1.desc"\n\toption = {\n\t\tname = OK_VANILLA\n\t}\n}\n'
LOC = 'l_{}:\n {}\n'


def change(kind="Skript", state="geändert", **more):
    return modnews.Change(kind, more.pop("name", "x"), more.pop("file", "common/buildings/x.txt"), state, **more)


class Reckoning(unittest.TestCase):
    def test_what_comes_first(self):
        rows = [change("Text EN"), change(), change("Event"), change("Text DE", hint="Bericht #5"), change("Karte"), change(state=wn.QUIET, hint="Fall: x"), change("Datei")]
        self.assertEqual([wn.level(c) for c in rows], [3, 2, 1, 1, 1, 3, 3])
        got = sorted(rows, key=wn.order)
        self.assertEqual((got[0].hint, {c.kind for c in got[1:3]}, got[3].kind), ("Bericht #5", {"Event", "Karte"}, "Skript"))

    def test_a_point_for_the_plan(self):
        p = wn.point(change("Event", "neu", name="STH_a.1 (2)", file="events/e.txt", hint="Bericht #5", need="Neues Spiel nötig", why="Karte", gap={"german": ["a"]}), "Workshop", "Beta 7e555e79")
        self.assertEqual((p["title"], p["head"]), ("STH_a.1 (Event, neu)", "Workshop → Beta 7e555e79"))
        for part in ("Von Workshop zu Beta 7e555e79: neu.", "events/e.txt", "#5", "Neues Spiel nötig", "Text fehlt: Deutsch"):
            self.assertIn(part, p["steps"])


    def test_reports_with_number_and_title(self):
        rows = [change("Event", name="STH_a.1"), change(name="building_b"), change(name="c")]
        modnews.mark(rows, [], [("Tradition · kaputt", {"STH_a.1"}, 23), ("Eigener Fall", {"STH_a.1", "building_b"}, 0)], ["common/buildings/x.txt"], [])
        self.assertEqual([c.hint for c in rows], ["Bericht #23: Tradition – kaputt · Fall: Eigener Fall · Testmod-Datei – Kopie ist veraltet", "Fall: Eigener Fall · Testmod-Datei – Kopie ist veraltet", "Testmod-Datei – Kopie ist veraltet"])
        rows[1].reports[7] = "Anderer"
        for _ in range(2):                                   # zweimal ändert nichts
            modnews.named(rows[1])
        self.assertTrue(rows[1].hint.startswith("Bericht #7: Anderer · Fall: Eigener Fall"))
        self.assertEqual(rows[1].hint.count("#7"), 1)
        p = wn.point(rows[0], "a", "b")
        self.assertIn("Bericht #23: Tradition", p["steps"])
        self.assertIn("/issues/23", p["steps"])
        self.assertEqual(modnews.mark(rows, [], [("Alt", {"c"})], [], []), None)      # ohne Nummer geht es auch


class Folders(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_new_objects_without_a_text(self):
        old = fill(self.d / "old", "t")
        new = fill(self.d / "new", "t", {
            "common/buildings/n.txt": BUILDING.format("building_none") + BUILDING.format("building_en") + BUILDING.format("building_both"), "events/n.txt": EVENT,
            "common/scripted_effects/n.txt": BUILDING.format("my_effect"), "common/on_actions/n.txt": BUILDING.format("on_x"),
            "localisation/english/n_l_english.yml": LOC.format("english", 'building_en:0 "a"\n BUILDING_BOTH:0 "a"\n STH_new.1.name:0 "a"'),
            "localisation/german/n_l_german.yml": LOC.format("german", 'building_both:0 "a"')})
        ch, _ = modnews.between(sides.Folder(old), sides.Folder(new))
        asked = []
        wn.gaps(ch, sides.Folder(new), lambda lang: asked.append(lang) or {"ok_vanilla"})
        got = {c.name: c.gap for c in ch if c.gap}
        self.assertEqual(set(got), {"building_none", "building_en", "STH_new.1"})
        self.assertEqual(got["building_none"], {"english": ["building_none"], "german": ["building_none"]})
        self.assertEqual(list(got["building_en"]), ["german"])
        self.assertEqual((got["STH_new.1"]["english"], got["STH_new.1"]["german"]), (["STH_new.1.desc"], ["STH_new.1.name", "STH_new.1.desc"]))
        self.assertEqual(asked, ["english", "german"])
        self.assertEqual(wn.gap_word(next(c for c in ch if c.name == "building_none")), "Englisch, Deutsch")

    def test_nothing_new_reads_no_texts(self):
        side = mock.Mock()
        wn.gaps([change(), change("Text EN", "neu", file="localisation/english/x.yml")], side)
        side.files.assert_not_called()

    @unittest.skipUnless(shutil.which("git"), "git fehlt")
    def test_the_last_commit_of_a_file(self):
        repo = self.d / "repo"
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        fill(repo, "one")
        commit(repo, "11111111 first")
        (repo / "events" / "e.txt").write_text("other = { x = 1 }\n", encoding="utf-8")
        commit(repo, "22222222 the event")
        (repo / "common" / "late.txt").write_text("late = { x = 1 }\n", encoding="utf-8")
        commit(repo, "33333333 something else")
        s = sides.Source(sides.BETA, repo)
        head = s.here()[1]
        self.assertEqual(wn.touched(s.repo, head, "events/e.txt")[0], "22222222 the event")
        self.assertEqual(wn.touched(s.repo, head, "common/buildings/b.txt")[0], "11111111 first")
        self.assertEqual(wn.touched(s.repo, head, "common/late.txt")[0], "33333333 something else")
        self.assertIsNone(wn.touched(s.repo, head, "common/buildings/b.txt", depth=1))      # so weit zurück sieht es nicht


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)
        self.addCleanup(role.keep, {})

    def wait(self, done):
        end = time.time() + 20
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(done())

    def repo(self, name, last):
        root = self.d / name
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        fill(root, "one")
        commit(root, "11111111")
        fill(root, "two", {"common/buildings/n.txt": BUILDING.format("building_none")})
        commit(root, last)
        return root

    def compare(self, **found):
        app, page = self.app, self.app.news_page
        app.cfg["mods"] = [{"path": str(v), "name": v.name, "kind": k} for k, v in found.items()]
        app.cfg.update(mod_beta="", mod_public="", dev_root="", release_root="", edition_of={})
        app.main.select(app.page_news)
        page.sources = []
        page.refresh()
        self.wait(lambda: page.sources and all(len(page.stands.get(x.id, ())) > (x.repo is not None) for x in page.now.values()))
        if len(page.sources) == 1:                                              # die beiden letzten Stände desselben Ordners
            page.cmb_old.current(1)
            page.cmb_new.current(0)
        page.run()
        self.wait(lambda: not app._busy)
        self.assertTrue(page.changes)
        return page

    def test_from_the_beta_into_the_plan(self):
        app = self.app
        page = self.compare(beta=self.repo("beta", "22222222"))
        t = page.tree
        self.assertEqual([(t.set(i, "first"), t.set(i, "name"), t.set(i, "gap")) for i in t.get_children()], [("1 zuerst", "STH_a.1", ""), ("2 danach", "building_none", "Englisch, Deutsch")])
        t.selection_set("1")
        self.wait(lambda: "Datei zuletzt geändert" in page.txt.get("1.0", "end"))
        self.assertIn("22222222", page.txt.get("1.0", "end"))
        self.assertIn("Text fehlt", page.txt.get("1.0", "end"))
        self.assertEqual(str(page.btn_plan.cget("state")), "normal")
        file = app.CASES.parent / "testplan.json"
        for n in (1, 1):                                     # zweimal: Es kommt nichts doppelt
            page.btn_plan.invoke()
            win = next(w for w in app.winfo_children() if isinstance(w, wn.Take))
            self.assertEqual([c.name for c in win.chosen()], ["STH_a.1"])      # von selbst nur, was zuerst kommt
            self.assertIn("1 Punkt", win.btn.cget("text"))
            win.btn.invoke()
            self.assertFalse(win.winfo_exists())
            self.assertEqual([p["title"] for p in app._testplan.plan.points], ["STH_a.1 (Event, geändert)"])
        self.assertIn("Schon da", str(app._testplan.var_info.get()))
        self.assertIn("STH_a.1", file.read_text(encoding="utf-8"))

    def test_nothing_from_the_development_leaves(self):
        app = self.app
        dev = self.repo("SecretDevRepo", "Fix for the secret thing")
        page = self.compare(public=fill(self.d / "shop", "old"), dev=dev)
        role.keep(app.cfg)
        self.assertEqual(str(page.btn_plan.cget("state")), "disabled")
        self.assertEqual(page.btn_plan._tip.text, wn.WHY)
        page.to_plan()                                       # auch auf anderem Weg nicht
        self.assertFalse([w for w in app.winfo_children() if isinstance(w, wn.Take)])
        page.tree.selection_set("0")
        self.wait(lambda: "secret thing" in page.txt.get("1.0", "end"))      # auf dem eigenen Bildschirm darf es stehen
        self.assertNotIn("secret", page.summary.lower())
        self.assertNotIn("building_none:", page.summary)
        log = "".join(line for _, line in app.activity.since(0)[0])
        files = [f for f in app.CASES.parent.rglob("*") if f.is_file() and f.suffix in (".json", ".txt", ".md", ".log") and f.name != "e.json"]
        for text in (log, *(f.read_text(encoding="utf-8", errors="replace") for f in files)):
            for word in ("secret thing", "building_none"):
                self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
