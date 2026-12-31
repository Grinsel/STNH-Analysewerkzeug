"""„Status ändern“ in „Meldungen“ (statusnow.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import autosync  # noqa: E402
import cases as cs  # noqa: E402
import online  # noqa: E402
import reposync as rs  # noqa: E402
import signin  # noqa: E402
import statusnow as sn  # noqa: E402
import statuspush  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_reposync import LINK, row  # noqa: E402


class GitHub:
    """Nachgestellt. Merkt sich die Kommentare."""

    def __init__(self, label="status: open", login="Dev", may=True, fail=None):
        self.login, self.label, self.may, self.fail, self.sent = login, label, may, fail, []

    def trusted(self):
        return self.may

    def ask(self, url, data=None, **k):
        if data is not None or not url.startswith(signin.API + "/issues/"):
            raise AssertionError(url)
        return {"labels": [{"name": "tag: Bug"}, {"name": self.label}]}

    def comment(self, no, text):
        if self.fail:
            raise self.fail
        self.sent.append((no, text))


class Rules(unittest.TestCase):
    def test_what_goes_out(self):
        g = GitHub()
        self.assertTrue(sn.send(g, 2, "angenommen"))
        self.assertEqual(g.sent, [(2, "Status: To be Fixed")])
        g = GitHub("status: to be fixed")
        self.assertFalse(sn.send(g, 2, "angenommen"))                            # steht dort schon so
        self.assertEqual(g.sent, [])
        self.assertTrue(sn.send(g, 2, "angenommen", always=True))                # eben ging ein anderer hinaus, der dort noch nicht gilt
        g.sent.clear()
        with self.assertRaises(online.NotThere):
            sn.send(GitHub(may=False), 2, "angenommen")
        self.assertEqual(g.sent, [])

    def test_opening_the_list_looks_at_most_every_five_minutes(self):
        for cfg, ago, want in (({}, 60, 0), ({}, 400, 1), ({autosync.EVERY: 0}, 9999, 0)):
            clock = autosync.Clock(SimpleNamespace(cfg=cfg), read=lambda: None)
            clock.last = time.monotonic() - ago
            with mock.patch.object(clock, "look") as look:
                clock.visit()
            self.assertEqual(look.call_count, want)


class InTheTool(AppCase):
    def make(self, i, status="gemeldet", link=True, **more):
        f = self.app.CASES / f"2026-12-01_10000{i}.json"
        self.app.CASES.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {i}", "desc": "x", "status": status, "link": f"{LINK}{i}" if link else "", "bugreport": {"vars": {"title": f"Fall {i}", "title_en": f"Bericht {i}"}, "txt": {}}} | more), encoding="utf-8")
        return f

    def wait(self, ready):
        end = time.time() + 5
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.app.update()
        self.assertTrue(ready())

    def look(self, *rows):
        """Wie beim stillen Nachsehen alle 30 Minuten."""
        self.app.refresh_cases()
        rs._quietly(self.app, list(rows), "")

    def case(self, i):
        self.app.refresh_cases()
        return next(c for c in self.app.known_cases if c.id.endswith(str(i)))

    def pick(self, *numbers):
        page = self.app.cases_page
        page.tree.selection_set([self.case(i).id for i in numbers])
        m = page.menu()
        at = next(i for i in range(m.index("end") + 1) if m.type(i) == "cascade" and "Status ändern" in m.entrycget(i, "label"))
        return m.nametowidget(m.entrycget(at, "menu"))

    @staticmethod
    def labels(sub):
        return [sub.entrycget(i, "label") for i in range(sub.index("end") + 1) if sub.type(i) == "radiobutton"]

    def ready(self, *rows):
        self.look(*rows)
        self.app.cases_page.fill()

    def test_one_click_changes_it_here_and_there(self):
        f, g = self.make(2), GitHub()
        self.ready(row(2))
        sub = self.pick(2)
        self.assertEqual(set(self.labels(sub)), set(rs.SHOWN))                      # alle, die es dort gibt
        self.assertIn("öffentlich", sub.entrycget("end", "label"))
        with mock.patch.object(signin, "Account", lambda: g):
            sub.invoke(self.labels(sub).index("angenommen"))
            self.wait(lambda: g.sent and getattr(self.app, "note_seen", None))
        self.assertEqual(g.sent, [(2, "Status: To be Fixed")])
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["status"], "angenommen")
        self.assertEqual(self.dialogs, [])
        self.look(row(2))                                                        # die Seite zeigt noch den alten: kein Rückfall
        self.assertEqual((self.case(2).status, sn.there(self.app, self.case(2))), ("angenommen", ""))

    def test_undo_says_so_there_too(self):
        self.make(2)
        g = GitHub()
        self.ready(row(2))
        sn.change(self.app, "behoben", [self.case(2)], g)
        self.wait(lambda: getattr(self.app, "note_seen", None))
        next(w for w in self.app.note_seen.winfo_children() if w.winfo_class() == "TButton").invoke()
        self.wait(lambda: len(g.sent) == 2)
        self.assertEqual([t for _, t in g.sent], ["Status: Fixed", "Status: Open"])
        self.assertEqual(self.case(2).status, "gemeldet")

    def test_without_rights_or_net_it_counts_only_here(self):
        for i, g in ((2, GitHub(may=False)), (3, GitHub(fail=online.NotThere("weg")))):
            self.make(i)
            self.ready(row(i))
            sn.change(self.app, "behoben", [self.case(i)], g)
            self.wait(lambda: "gilt nur bei dir" in self.app.var_info.get())
            self.assertEqual((g.sent, self.case(i).status, self.app.repo.decided.get(self.case(i).id)), ([], "behoben", None))

    def test_a_draft_stays_private(self):
        self.make(2, "Entwurf", link=False)
        self.ready()
        sub = self.pick(2)
        self.assertEqual(self.labels(sub), list(cs.STATUS))
        self.assertIn("nur bei dir", sub.entrycget("end", "label"))
        g = GitHub()
        sn.change(self.app, "bereit", [self.case(2)], g)
        self.assertEqual((g.sent, self.case(2).status), ([], "bereit"))

    def test_several_or_not_signed_in_show_the_window_first(self):
        for i in (2, 3):
            self.make(i)
        self.ready(row(2), row(3))
        for numbers, g in (((2, 3), GitHub()), ((2,), GitHub(login=""))):
            with mock.patch.object(statuspush, "Window") as w:
                sn.change(self.app, "angenommen" if len(numbers) > 1 else "behoben", [self.case(i) for i in numbers], g)
            self.assertEqual(([x.no for x in w.call_args.args[2]], g.sent), (list(numbers), []))

    def test_everybody_else_sees_it(self):
        f = self.make(2)
        self.ready(row(2))                                                       # gleich auf beiden Seiten
        self.look(row(2, status="fixed"))                                        # jemand hat es dort geändert
        page, c = self.app.cases_page, self.case(2)
        self.assertIn("behoben", page.tree.set(c.id, "status"))
        self.assertIn("behoben", page._parts(c, "status"))
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["status"], "gemeldet")      # der Fall selbst bleibt
        self.app.cfg[rs.AUTO] = True
        self.look(row(2, status="fixed"))
        self.assertEqual((self.case(2).status, sn.there(self.app, self.case(2))), ("behoben", ""))

    def test_an_own_change_is_never_covered(self):
        self.make(2)
        self.ready(row(2))
        sn.change(self.app, "abgelehnt", [self.case(2)], GitHub(may=False))
        self.wait(lambda: "gilt nur bei dir" in self.app.var_info.get())
        self.app.cfg[rs.AUTO] = True
        self.look(row(2, status="fixed"))
        self.assertEqual((self.case(2).status, sn.there(self.app, self.case(2))), ("abgelehnt", ""))

    def test_two_quick_changes_and_a_slow_page(self):
        self.make(2)
        g = GitHub()
        self.ready(row(2))
        self.app.cfg[rs.AUTO] = True
        for n, status in enumerate(("angenommen", "behoben"), 1):
            sn.change(self.app, status, [self.case(2)], g)
            self.wait(lambda: len(g.sent) == n and self.app.repo.decided[self.case(2).id].get("sent") == rs.SENT)
        for late in ("open", "to be fixed", "fixed"):
            self.look(row(2, status=late))
            self.assertEqual(self.case(2).status, "behoben")


if __name__ == "__main__":
    unittest.main()
