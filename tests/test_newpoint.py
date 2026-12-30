"""Punkte für Tester anlegen (newpoint.py). Kein Test geht ins Internet. Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import newpoint as np  # noqa: E402
import online  # noqa: E402
import role  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase, NoKey  # noqa: E402

BODY = """### Report

### Mod version

1246eb5e (beta)

### Summary

Sammlung

### Points

- [ ] 1 Undine
    Look
    See #35
    Expected: Jump
- [x] 3.2 Trade

### Screenshots

_No response_
"""


class Texts(unittest.TestCase):
    def test_a_point_like_the_page_writes_it(self):
        self.assertEqual(np.points("Titel", "Was zu tun ist\n\n  noch etwas ", "was richtig wäre\nzweite Zeile", 35, 4),
                         "- [ ] 4 Titel\n    Was zu tun ist\n    noch etwas\n    See #35\n    Expected: was richtig wäre\n    zweite Zeile")
        self.assertEqual(np.points(" A\nB ", "", "", 0), "- [ ] 1 A B")

    def test_nothing_typed_can_look_like_another_point_or_heading(self):
        text = np.points("### x", "- [ ] 9 falsch\n### Points\n[x] y\n@kira schau", "# z", 0)
        self.assertEqual(sum(bool(np.POINT.fullmatch(x)) for x in text.splitlines()), 1)
        self.assertNotRegex(text, r"(?m)^\s*#")
        self.assertNotIn("@kira", text)
        self.assertEqual(np.whole("v", "### a\nb", "- [ ] 1 x").count("### "), 3)

    def test_added_at_the_end_and_nothing_else_changes(self):
        self.assertEqual(np.following(BODY), 4)
        new = np.add(BODY, "- [ ] 4 Neu\n    Tu es")
        self.assertEqual(new, BODY.replace("- [x] 3.2 Trade\n", "- [x] 3.2 Trade\n- [ ] 4 Neu\n    Tu es\n"))
        crlf = BODY.replace("\n", "\r\n")
        self.assertEqual(np.add(crlf, "- [ ] 4 Neu\n    Tu es"), new.replace("\n", "\r\n"))
        self.assertEqual(np.following(crlf), 4)
        last = "### Points\n\n- [ ] 1 A"
        self.assertEqual(np.add(last, "- [ ] 2 B"), last + "\n- [ ] 2 B")
        self.assertEqual(np.add("### Points\n\n### Next\n\nx", "- [ ] 1 A"), "### Points\n\n- [ ] 1 A\n\n### Next\n\nx")
        self.assertEqual(np.add("### Points\n\n```\n- [ ] 1 A\n```\n\n### N", "- [ ] 2 B"), "### Points\n\n```\n- [ ] 1 A\n- [ ] 2 B\n```\n\n### N")
        for bad in ("", "Text ohne Abschnitt", "#### Points\nx"):
            self.assertEqual(np.add(bad, "x"), "")


class Remote:
    """Ein Beitrag bei GitHub. between: was zwischendurch mit ihm geschieht, je Lesen eines."""

    def __init__(self, body, between=(), answer=None, keep=True):
        self.now, self.between, self.answer, self.keep, self.wrote, self.login = body, list(between), answer, keep, [], "Tester"

    def body(self, no):
        got = self.now
        if self.between and (new := self.between.pop(0)):
            self.now = new
        return got

    def rewrite(self, no, text):
        self.wrote.append(text)
        if self.keep:
            self.now = text
        if self.answer:
            raise self.answer


class Appending(unittest.TestCase):
    MAKE = staticmethod(lambda no: f"- [ ] {no} Neu")

    def test_read_write_look(self):
        r = Remote(BODY)
        self.assertEqual(np.append(r, 82, self.MAKE), 4)
        self.assertEqual(r.wrote, [np.add(BODY, "- [ ] 4 Neu")])

    def test_changed_in_between_is_read_again(self):
        other = np.add(BODY, "- [ ] 4 Von Kira")
        r = Remote(BODY, [other])
        self.assertEqual(np.append(r, 82, self.MAKE), 5)
        self.assertEqual(len(r.wrote), 1)
        self.assertIn("Von Kira", r.now)                     # nie überschrieben
        r = Remote(BODY, [np.add(BODY, f"- [ ] {n} K") for n in range(4, 20)])
        with self.assertRaises(np.Moved):
            np.append(r, 82, self.MAKE)
        self.assertEqual(r.wrote, [])

    def test_unsure_is_settled_by_looking(self):
        self.assertEqual(np.append(Remote(BODY, answer=signin.Unsure("?")), 82, self.MAKE), 4)
        with self.assertRaises(signin.Unsure):
            np.append(Remote(BODY, answer=signin.Unsure("?"), keep=False), 82, self.MAKE)
        with self.assertRaises(np.Moved):
            np.append(Remote(BODY, keep=False), 82, self.MAKE)
        with self.assertRaises(np.Moved):
            np.append(Remote("Ohne"), 82, self.MAKE)

    def test_the_requests(self):
        account, sent = signin.Account(NoKey("x")), []
        account.vault.kept = {"token": "geheim", "until": 0, "refresh": "", "refresh_until": 0, "login": "Tester"}
        with mock.patch.object(signin, "send", lambda url, data=None, token="", **kw: (sent.append((url, data, kw)), (200, {"body": "x"}))[1]):
            self.assertEqual(account.body(82), "x")
            account.rewrite(82, "neu")
        self.assertEqual(sent, [(signin.API + "/issues/82", None, {}), (signin.API + "/issues/82", {"body": "neu"}, {"method": "PATCH"})])


def plan(no, who, **more):
    return {"number": no, "kind": "test plan", "title": f"[Test plan] P{no}", "status": "open", "closed": "", "reporter": who, "points": [{"no": "1", "title": "A"}]} | more


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.app.CASES.mkdir(exist_ok=True)
        self.app.version = "1246eb5e"
        self.account = mock.Mock(login="Tester")
        self.account.may_push.return_value = False
        self.account.report.return_value = 90
        self.rows = [plan(82, "Spock"), plan(83, "tester"), plan(84, "Tester", bot=True)]

    def open(self, **more):
        w = np.Window(self.app, get=lambda: self.rows, account=self.account, **more)
        self.wait(w)
        self.addCleanup(lambda: w.winfo_exists() and w.destroy())
        return w

    def wait(self, w):
        end = time.time() + 10
        self.app.update()
        while w.busy and time.time() < end:
            self.app.update()
            time.sleep(.01)
        for _ in range(3):
            self.app.update()

    def ways(self, w):
        return {r.winfo_children()[0].cget("text").split()[0]: str(r.winfo_children()[0].cget("state")) for r in w.where.winfo_children()}

    def test_who_may_add_where(self):
        w = self.open()
        self.assertEqual(self.ways(w), {"Neuer": "normal", "#82": "disabled", "#83": "normal", "#84": "disabled"})
        self.assertIn("nur das Team", w.where.winfo_children()[1].winfo_children()[1].cget("text"))
        w.destroy()
        self.account.may_push.return_value = True
        self.assertEqual(set(self.ways(self.open()).values()), {"normal"})
        self.account.login = ""
        self.assertEqual(self.ways(self.open()), {"Neuer": "normal", "#82": "disabled", "#83": "disabled", "#84": "disabled"})

    def test_a_new_plan_and_then_the_next_point_into_it(self):
        w = self.open(title="Undine", report=35)
        self.assertEqual(str(w.btn.cget("state")), "normal")
        w.txt.insert("1.0", "Look at it")
        w.var_expect.set("It jumps")
        w.var_about.set("Undine space")
        self.app.update()
        want = "### Mod version\n\n1246eb5e (beta)\n\n### Summary\n\nUndine space\n\n### Points\n\n- [ ] 1 Undine\n    Look at it\n    See #35\n    Expected: It jumps"
        self.assertIn(want, w.box.get("1.0", "end"))
        w.btn.invoke()                                       # die Rückfrage im Test sagt Nein
        self.account.report.assert_not_called()
        self.assertIn("Look at it", self.dialogs[-1]["message"])
        with mock.patch.object(np.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.account.report.assert_called_once_with("[Test plan] Undine space", want)
        self.assertEqual((w.var_plan.get(), w.var_title.get(), self.ways(w)["#90"]), (90, "", "normal"))
        self.assertIn("Plan #90", w.lbl.cget("text"))
        remote = Remote(want)
        self.account.body, self.account.rewrite = remote.body, remote.rewrite
        w.var_title.set("Second")
        self.assertIn("- [ ] 2 Second", w.box.get("1.0", "end"))
        with mock.patch.object(np.messagebox, "askyesno", return_value=True):
            w.btn.invoke()
            self.wait(w)
        self.assertEqual(remote.now, want + "\n- [ ] 2 Second")
        self.assertIn("Punkt 2", w.lbl.cget("text"))
        w.close()
        self.assertFalse(w.winfo_exists())

    def test_what_must_not_go_out(self):
        w = self.open()
        self.assertEqual(str(w.btn.cget("state")), "disabled")      # ohne Titel
        w.var_title.set("x")
        self.assertEqual(str(w.btn.cget("state")), "normal")
        w.var_report.set("abc")
        self.assertEqual(str(w.btn.cget("state")), "disabled")
        w.var_report.set("https://spock55000.github.io/stnh-reports/report/12.html")
        self.assertIn("See #12", w.box.get("1.0", "end"))
        with mock.patch.object(role, "_words", ("secret-mod",)):
            w.var_expect.set("like in secret-mod")
            self.assertEqual(str(w.btn.cget("state")), "disabled")
            self.assertIn("Entwicklungsstand", w.lbl_warn.cget("text"))
        w.var_expect.set("")

    def test_a_failure_keeps_everything(self):
        self.account.report.side_effect = signin.Unsure("unklar")
        w = self.open(title="A")
        asked = []
        with mock.patch.object(np.messagebox, "askyesno", lambda title, text, **k: asked.append(text) or True):
            w.btn.invoke()
            self.wait(w)
            self.assertEqual((w.var_title.get(), w.lbl.cget("text")), ("A", "unklar"))
            w.btn.invoke()
            self.wait(w)
        self.assertTrue(any("unklar, ob der letzte" in x for x in asked))

    def test_without_the_page_a_new_plan_still_works(self):
        def broken():
            raise online.NotThere("kein Internet")
        w = np.Window(self.app, title="A", get=broken, account=self.account)
        self.wait(w)
        self.assertIn("kein Internet", w.lbl.cget("text"))
        self.assertEqual((list(self.ways(w)), str(w.btn.cget("state"))), (["Neuer"], "normal"))
        w.destroy()

    def test_from_a_case(self):
        app = self.app
        f = app.CASES / "2026-12-01_100001.json"
        f.write_text(json.dumps({"title": "Meiner", "desc": "x", "status": "gemeldet", "report": "https://github.com/Spock55000/stnh-reports/issues/35", "sent": True}), encoding="utf-8")
        app.refresh_cases()
        app.repo.links = {"x": {"no": 35, "title": "[Bug] Jump drive fails", "who": "Tester"}}
        with mock.patch.object(online, "fetch", lambda *a: []), mock.patch.object(signin, "Account", lambda *a: self.account):
            w = np.from_case(app, app.known_cases[0])
            self.wait(w)
        self.assertEqual((w.var_title.get(), w.var_report.get()), ("Jump drive fails", "#35"))
        w.destroy()
        app.cases_page.fill()
        app.cases_page.tree.selection_set(f.stem)
        m = app.cases_page.menu()
        self.assertTrue(any("Punkt für andere Tester" in str(m.entrycget(i, "label")) for i in range(m.index("end") + 1) if m.type(i) == "command"))


if __name__ == "__main__":
    unittest.main()
