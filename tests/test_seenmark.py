"""„Angesehen“ im Berichte-Repo (seenmark.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import online  # noqa: E402
import role  # noqa: E402
import seenmark as sm  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase  # noqa: E402


class GitHub:
    """Nachgestellt. Merkt sich, was geschrieben wurde."""

    def __init__(self, *labels, login="Dev", state="open", author="Tester", trusted=True, net=True):
        self.login, self.labels, self.state, self.author, self.may, self.net, self.sent = login, list(labels), state, author, trusted, net, []

    def trusted(self):
        if not self.net:
            raise online.NotThere("weg")
        return self.may

    def ask(self, url, data=None, **k):
        if not url.startswith(signin.API + "/issues/42"):
            raise AssertionError(url)
        if data is None:
            return {"labels": [{"name": n} for n in self.labels], "state": self.state, "user": {"login": self.author}}
        self.sent.append((url.rpartition("/")[2], data))
        self.labels = [n for n in self.labels if not n.startswith("status: ")] + data["labels"]
        return []


class Rules(unittest.TestCase):
    def test_only_what_is_still_open_and_not_your_own(self):
        g = GitHub("bug", sm.OPEN)
        self.assertTrue(sm.mark(g, 42))
        self.assertEqual(g.sent, [("labels", {"labels": [sm.SEEN]})])
        for g in (GitHub("bug", "status: confirmed"), GitHub(sm.OPEN, "status: fixed"), GitHub("bug"), GitHub(sm.OPEN, state="closed"), GitHub(sm.OPEN, author="dev"), GitHub(sm.OPEN, trusted=False)):
            self.assertFalse(sm.mark(g, 42))
            self.assertEqual(g.sent, [])

    def test_back_never_overwrites_a_newer_status(self):
        g = GitHub("bug", sm.SEEN)
        self.assertTrue(sm.back(g, 42))
        self.assertEqual(g.sent, [("labels", {"labels": [sm.OPEN]})])
        g = GitHub("status: to be fixed")
        self.assertFalse(sm.back(g, 42))
        self.assertEqual(g.sent, [])


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.app.cfg["role"] = role.DEV
        self.app.cfg.pop(sm.KEY, None)
        self.app.repo.links = {"x": {"no": 42, "who": "Tester", "title": "T", "names": [], "status": "gemeldet", "raw": "open", "kind": "bug"}}

    def until(self, done, secs=5):
        end = time.time() + secs
        while not done() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        return done()

    def test_asks_once_then_quietly_with_a_way_back(self):
        app, g = self.app, GitHub(sm.OPEN)
        with mock.patch.object(sm.messagebox, "askyesno", return_value=True) as ask:
            sm.opened(app, 42, g)
            self.assertTrue(self.until(lambda: getattr(app, "note_seen", None)))
            self.assertEqual((ask.call_count, app.cfg[sm.KEY], sm.row(app, 42)["raw"]), (1, True, "seen"))
            sm.opened(app, 42, g)                                                # steht schon da
            app.note_seen.winfo_children()[0].invoke()
            self.assertTrue(self.until(lambda: sm.row(app, 42)["raw"] == "open"))
            self.assertEqual([d["labels"] for _, d in g.sent], [[sm.SEEN], [sm.OPEN]])
            sm.opened(app, 42, g)
            self.assertTrue(self.until(lambda: len(g.sent) == 3))
            self.assertEqual(ask.call_count, 1)

    def test_no_means_never(self):
        app, g = self.app, GitHub(sm.OPEN)
        with mock.patch.object(sm.messagebox, "askyesno", return_value=False) as ask:
            sm.opened(app, 42, g)
            sm.opened(app, 42, g)
        self.assertEqual((ask.call_count, app.cfg[sm.KEY]), (1, False))
        self.assertFalse(self.until(lambda: g.sent, .3))

    def test_nobody_else_is_even_asked(self):
        app, g = self.app, GitHub(sm.OPEN)
        with mock.patch.object(sm.messagebox, "askyesno", side_effect=AssertionError("gefragt")):
            app.cfg["role"] = role.TESTER
            sm.opened(app, 42, g)
            app.cfg["role"] = role.DEV
            sm.opened(app, 42, GitHub(sm.OPEN, login=""))                        # nicht angemeldet
            app.repo.links["x"]["raw"] = "confirmed"
            sm.opened(app, 42, g)
            app.repo.links["x"].update(raw="open", who="Dev")
            app.repo.me = "Dev"
            sm.opened(app, 42, g)                                                # der eigene
            sm.opened(app, 7, g)                                                 # unbekannt
        self.assertFalse(self.until(lambda: g.sent, .3))

    def test_without_net_nothing_happens_and_nothing_is_said(self):
        app, g = self.app, GitHub(sm.OPEN, net=False)
        app.cfg[sm.KEY] = True
        before = app.var_info.get()
        sm.opened(app, 42, g)
        self.assertFalse(self.until(lambda: g.sent or getattr(app, "note_seen", None), .4))
        self.assertEqual(app.var_info.get(), before)


class Shown(unittest.TestCase):
    def test_seen_is_newer_but_never_a_conflict(self):
        import reposync as rs
        from test_reposync import LINK, case, row
        got = rs.compare([row(2, "seen")], [case(2, "gemeldet", f"{LINK}2")])
        self.assertEqual((len(got.newer), got.differs, got.ahead), (1, [], []))
        self.assertIn("👀", rs.shown_status(row(2, "seen")))


if __name__ == "__main__":
    unittest.main()
