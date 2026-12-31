"""Trefferquote und Sperre für unbestätigte Funde (verdicts.py, proof.py). Kein Test fragt eine KI. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bundles  # noqa: E402
import cases  # noqa: E402
import collect  # noqa: E402
import proof  # noqa: E402
import report as rp  # noqa: E402
import sweep  # noqa: E402
import tellrepo  # noqa: E402
import test_sweep  # noqa: E402
import textrefs  # noqa: E402
import verdicts as v  # noqa: E402
from appcase import AppCase  # noqa: E402

F = lambda cause, kind="Text", mark="m1", model="qwen", area="civics": v.Find("beta", area, kind, cause, mark, model)


class Rules(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "g" / "urteile.json"
        self.book = v.Book(self.file)

    def test_the_numbers_from_the_civics(self):
        for n in range(21):
            self.book.add(F(f"c{n}", "Text" if n % 2 else "Wirkung", model="Claude"), v.CLAUDE, v.YES if n < 13 else v.NO, "x")
        got = v.rates(v.Book(self.file), "beta", "civics", [F(f"c{n}", model="Claude") for n in range(20, 31)] + [F("t", model=v.OWN)])
        self.assertEqual(got["Claude", ""].text("Claude"), "Claude: 13 von 21 geprüften Funden bestätigt (62 %), 8 widerlegt.")
        self.assertEqual(got["Claude", ""].left, 11)
        self.assertEqual(sum(r.judged for (m, kind), r in got.items() if m == "Claude" and kind), 21)
        self.assertEqual((got[v.OWN, ""].judged, got[v.OWN, ""].left), (0, 1))                 # ohne KI zählt eigens
        self.assertEqual(v.rates(self.book, "public", "civics", []), {})

    def test_old_finds_of_a_local_ai_do_not_count(self):
        for n in range(30):
            self.book.add(F(f"a{n}", model="qwen3.8:27b"), v.CLAUDE, v.NO, "x")
        self.book.add(F("b", model="Claude"), v.CLAUDE, v.YES, "x")
        got = v.rates(v.Book(self.file), "beta", "civics", [])
        self.assertEqual((got["qwen3.8:27b", ""].judged, got["qwen3.8:27b", ""].old, got["Claude", ""].judged), (0, 30, 1))
        self.assertIn("30 frühere Urteile", got["qwen3.8:27b", ""].text("qwen3.8:27b"))
        self.assertEqual(len(v.Book(self.file).rows), 31)                                      # gelöscht wird keins

    def test_percent_only_with_enough(self):
        self.assertEqual((v.Rate(10, 9).percent, v.Rate(10, 10).percent, v.Rate(10, 9, 5).percent), ("", "50 %", ""))      # „unklar“ zählt für keine Seite

    def test_who_counts_when_they_disagree(self):
        for by, says in ((v.CLAUDE, v.YES), (v.TEST, v.NO), (v.DEV, v.YES)):
            self.assertTrue(self.book.add(F("a"), by, says, "x"))
            self.assertEqual(self.book.of(F("a"))["by"], by)
        self.assertFalse(self.book.add(F("a"), v.DEV, v.YES, "x"))
        self.assertEqual([(r["by"], r["says"]) for r in self.book.valid("beta", "civics")], [(v.DEV, v.YES)])
        self.book.add(F("a", mark="m2"), v.CLAUDE, v.NO, "x")                                  # der Eintrag hat sich geändert: ein neuer Fund
        self.assertEqual(len(v.Book(self.file).valid("beta", "civics")), 2)

    def test_a_broken_file_is_never_overwritten(self):
        self.file.parent.mkdir()
        self.file.write_text("{halb", encoding="utf-8")
        book = v.Book(self.file)
        book.add(F("a"), v.CLAUDE, v.YES)
        self.assertEqual((book.lost, self.file.read_text(encoding="utf-8")), (True, "{halb"))

    def test_older_cases(self):
        for d, want in (({"desc": "x"}, ""), ({"desc": "Von der Großprüfung ohne KI gefunden, steht so in den Dateien."}, proof.SURE), ({"desc": "Verdacht der lokalen KI, von Claude gegengeprüft: bestätigt. x"}, proof.CLAUDE),
                        ({"desc": "steht so in den Dateien", "proof": ""}, "")):
            self.assertEqual(proof.of(d), want, d)
        self.assertEqual([proof.unproven(*x) for x in (("sweep", "Entwurf", "", ""), ("sweep", "bereit", "", proof.ANYWAY), ("sweep", "gemeldet", "", ""), ("sweep", "Entwurf", "http", ""), ("", "Entwurf", "", ""), ("sweep", "Entwurf", "", proof.SEEN))],
                         [True, True, False, False, False, False])

    def test_what_the_report_says(self):
        r = rp.Report(title="T", problem="p", cause="because", mod_version="1", unproven=True, guessed=True)
        self.assertTrue(r.body().startswith(rp.UNPROVEN) and r.short_body().startswith(rp.UNPROVEN))
        self.assertIn("not verified", r.body())
        text = tellrepo.body(r, [])
        self.assertLess(text.index("Unconfirmed suspicion"), text.index("### Cause"))
        self.assertIn("Assumption by an AI", text)
        plain = rp.Report(title="T", problem="p", cause="because").body()
        self.assertNotIn("nconfirmed", plain)
        self.assertIn("**Possible cause**", plain)

    def test_collected_only_says_confirmed_if_all_are(self):
        def group(says, cause):
            g = sweep.Group(sweep.MAYBE, "Text", cause)
            g.rows.append({"key": cause, "name": "", "note": "n", "english": "e", "place": "a.txt:1", "quote": "q", "claude": {"says": says, "why": "w"} if says else None})
            return g
        good, bad = group(v.YES, "a"), group("", "b")
        d = collect.draft(textrefs, [good], "", "", "beta", "sweep")
        self.assertEqual(d["proof"], proof.CLAUDE)
        self.assertNotIn("not confirmed", json.dumps(d))
        d2 = collect.draft(textrefs, [good, bad], "", "", "beta", "sweep")
        self.assertEqual(d2["proof"], "")
        line = {x.split(" ")[1]: x for x in d2["bugreport"]["txt"]["problem"].split("\n") if x.startswith("- ")}
        self.assertEqual(["not confirmed" in line[f"`{k}`"] for k in "ab"], [False, True])
        self.assertEqual(collect.append(d, [bad])["proof"], "")
        self.assertNotIn("proof", collect.append({"desc": "eigener Fall"}, [bad]))


class Locked(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        self.file = app.CASES / "2026-12-01_100000.json"
        self.file.write_text(json.dumps({"when": "2026-12-01 10:00", "title": "Fund", "desc": "Verdacht", "status": "Entwurf", "auto": "sweep", "proof": "", "log_ids": {"sweep verdacht text a": "a"},
                                         "bugreport": {"vars": {"title": "Finding", "mod_version": "aaaa1111"}, "txt": {"problem": "p"}}}), encoding="utf-8")
        app.refresh_cases()
        app.cases_page.fill()
        app.open_case_file(self.file)
        self.page = app.report_page

    def test_nothing_goes_out_until_somebody_confirms(self):
        app, page = self.app, self.page
        self.assertEqual(app.cases_page.tree.set(self.file.stem, "kind"), "Unbestätigt")
        self.assertTrue(page.row_proof.winfo_manager())
        with mock.patch.object(app, "copy_str") as copied:
            for act in (lambda: page.copy_part("x", 1), page.next_step, page._make_package, lambda: tellrepo.show(app), lambda: page.set_status("bereit")):
                app.var_info.set("")
                act()
                self.assertIn("Unbestätigter Verdacht", app.var_info.get())
        copied.assert_not_called()
        self.assertEqual((page.status, getattr(app, "_tellrepo", None)), ("Entwurf", None))
        app.new_case()
        app.cases_page.tree.selection_set(self.file.stem)
        app.cases_page.cmb_set.current(cases.STATUS.index("bereit"))
        app.cases_page.set_status()                                                           # auch nicht über die Übersicht
        self.assertEqual(json.loads(self.file.read_text(encoding="utf-8"))["status"], "Entwurf")
        app.open_case_file(self.file)
        app.prove(proof.SEEN)
        self.assertEqual(page.row_proof.winfo_manager(), "")
        page.set_status("bereit")
        self.assertEqual((page.status, json.loads(self.file.read_text(encoding="utf-8"))["proof"]), ("bereit", proof.SEEN))
        self.assertNotIn("nconfirmed", page.build().body())

    def test_the_way_out_says_so_in_the_report(self):
        self.page._anyway()                                                                   # die Rückfrage im Test sagt Nein
        self.assertTrue(self.app.held)
        with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
            self.page._anyway()
        self.assertEqual((self.app.held, self.app.unproven), (False, True))
        self.assertTrue(self.page.build().body().startswith(rp.UNPROVEN))

    def test_own_observations_are_free(self):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", "Der Text ist im Spiel leer")
        self.assertTrue(app.may_send() and not self.page.row_proof.winfo_manager())
        app._last_bug_analysis, app._result = "### Ursache\nDer Schlüssel foo_bar_x fehlt in der Datei a.yml", "unklar"
        self.assertTrue(self.page._guessed("Der Schlüssel `foo_bar_x` fehlt in der Datei a.yml"))
        self.assertFalse(self.page._guessed("Das habe ich selbst herausgefunden, ganz ohne KI."))
        app._result = "belegt"
        self.assertFalse(self.page._guessed("Der Schlüssel `foo_bar_x` fehlt in der Datei a.yml"))


def verdicts_shown(box) -> list[str]:
    return [w.cget("text") for f in box.winfo_children() for r in f.winfo_children() for w in r.winfo_children() if w.winfo_class() == "TRadiobutton"]


class InMidas(test_sweep.InTheTool):
    def test_verdicts_by_hand_rate_and_drafts(self):
        app, win = self.app, self.win
        self.answer = lambda p: "\n".join(f'P{n} | A | "leader_class" | passt nicht' for n in range(1, 14))
        with mock.patch.object(sweep, "quoted", lambda *a: True), mock.patch.object(win.area, "excused", lambda *a: False):
            win.run_ai()
            self.wait()
        doubt = [i for i, g in win.rows.items() if g.level == sweep.MAYBE and not g.own]
        self.assertGreater(len(doubt), 1)
        self.assertIn(" 0 frühere Urteile", win.var_rate.get())                                 # Funde einer lokalen KI
        win.tree.selection_set(doubt[0])
        app.update()
        box = sweep.Judge(win)
        self.assertEqual(str(box.btn.cget("state")), "disabled")
        box.var.set("widerlegt")
        box.why.set("steht so im Grundspiel")
        box.save()
        self.assertIn(" 1 frühere Urteile", win.var_rate.get())
        win.tree.selection_set(doubt[0])
        app.update()
        self.assertEqual(str(win.btn_make.cget("state")), "disabled")                          # Widerlegtes wird kein Entwurf
        win.tree.selection_set(doubt[1])
        win.make()
        case, = app.known_cases
        self.assertTrue(case.held)
        win.judge([win.rows[doubt[1]]], v.CLAUDE, "bestätigt", "ist so")
        app.update()
        app.refresh_cases()
        self.assertFalse(app.known_cases[0].unproven)                                          # nachträglich bestätigt: frei
        cases.write_fields(case.file, status="abgelehnt")
        app.refresh_cases()
        win.regroup()
        self.assertIn(" 2 frühere Urteile", win.var_rate.get())                                           # die Entwickler gelten vor Claude
        win.load()
        self.assertIn(" 2 frühere Urteile", win.var_rate.get())
        sweep.Rates(win).destroy()


    def suspect(self, n=2):
        """Verdachtsfälle, die das Werkzeug ohne KI gefunden hat."""
        key = next(iter(self.win.world.items))
        self.win.state_.sure += [{"level": sweep.MAYBE, "kind": "Aufstieg", "key": key, "cause": f"probe {i}", "note": "n", "english": "e", "place": "a.txt:1", "name": "", "mark": "m"} for i in range(n)]
        self.win.regroup()

    def test_the_number_above_is_the_number_of_rows(self):
        app, win = self.app, self.win
        win.run()
        self.wait()
        self.suspect()
        self.answer = lambda p: "\n".join(f'P{n} | A | "leader_class" | passt nicht' for n in range(1, 14))
        with mock.patch.object(sweep, "quoted", lambda *a: True), mock.patch.object(win.area, "excused", lambda *a: False):
            win.run_ai()
            self.wait()
        cell = lambda: {i: win.tree.set(i, "claude") for i in win.tree.get_children()}
        self.assertTrue(all(cell().values()))                                                  # keine Zelle bleibt leer
        self.assertEqual({win.rows[i].level for i, x in cell().items() if x == "sicher"}, {sweep.SURE})
        self.assertEqual(set(win.waits), {"m", v.OWN})                                         # beide Quellen
        for model in ("m", v.OWN):
            waiting = [i for i, x in cell().items() if x == ("vom Werkzeug gefunden" if model == v.OWN else "lokale KI: ja")]
            self.assertTrue(win.waits[model].told.startswith(f"{len(waiting)} "), (model, win.waits[model].told))
            win.var_search.set("gibt es nicht")
            win.waits[model].invoke()                                                          # der Klick zeigt genau diese, andere Filter gelten nicht
            self.assertEqual((set(win.tree.get_children()), win.var_search.get()), (set(waiting), ""))
            win.waits[model].invoke()
            self.assertGreater(len(win.tree.get_children()), len(waiting))
        win.waits[v.OWN].invoke()
        n = len(win.tree.get_children())
        win.judge([win.rows[win.tree.get_children()[0]]], v.TEST, "bestätigt", "gesehen")
        self.assertEqual(len(win.tree.get_children()), n - 1)
        win.every()
        self.assertIn("bestätigt (Test im Spiel)", cell().values())
        win.run_ai()                                                                           # nichts mehr zu tun: Der Knopf sagt es
        self.wait()
        self.assertIn("Die lokale KI ist fertig. Für die", win.var_state.get())

    def test_a_certain_finding_can_be_no_bug(self):
        app, win = self.app, self.win
        win.run()
        self.wait()
        before = win.var_rate.get()
        i, g = next((i, g) for i, g in win.rows.items() if g.level == sweep.SURE)
        win.tree.selection_set(i)
        app.update()
        self.assertEqual(str(win.btn_judge.cget("state")), "normal")
        box = sweep.Judge(win)
        self.assertEqual(verdicts_shown(box), ["kein Fehler", "doch ein Fehler"])
        box.var.set(v.NO)
        box.why.set("nur eine Hilfseigenschaft")
        box.save()
        g = win.rows[i]
        self.assertEqual((g.standing, g.refuted, g.ready, win.tree.set(i, "claude")), ("kein Fehler (Tester)", True, False, "kein Fehler (Tester)"))
        self.assertEqual(win.var_rate.get(), before)                                           # die Quote zählt nur Verdachtsfälle
        self.assertFalse(any(g in b.found for b in bundles.propose(win.area, win.found, [], app.edition)))
        self.assertEqual(sweep.create(win.area, [g], app.CASES, "v", "beta"), [])
        win.run()                                                                              # noch einmal geprüft, der Eintrag ist derselbe
        self.wait()
        self.assertTrue(win.rows[i].refuted)
        for x in win.state_.sure:
            x["mark"] = "anders"                                                               # der Eintrag hat sich geändert: Der Fund kommt wieder
        win.regroup()
        self.assertEqual((win.rows[i].standing, win.rows[i].ready), ("sicher", True))

    def test_the_book_counts_even_if_the_entry_forgot(self):
        win = self.win
        win.run()
        self.wait()
        self.suspect()
        g = next(g for g in win.found if g.level != sweep.SURE)
        win.book.add(g.find(win.edition, win.area_id), v.DEV, v.NO, "so gewollt")
        win.regroup()
        g = next(x for x in win.found if win._id(x) == win._id(g))
        self.assertEqual((g.standing, g.refuted, g.rows[0].get("claude")), ("widerlegt (Entwickler)", True, None))


for _name in [n for n in dir(test_sweep.InTheTool) if n.startswith("test_")]:                  # die laufen schon in test_sweep.py
    setattr(InMidas, _name, None)


if __name__ == "__main__":
    unittest.main()
