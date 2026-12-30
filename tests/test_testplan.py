"""Testplan (testplan.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import retested  # noqa: E402
import places  # noqa: E402
import testplan as tp  # noqa: E402
from appcase import AppCase  # noqa: E402

LIST = """TESTPLAN Durchgang 5
Bitte immer mit debugtooltip.

UNDINE
======
[ ] 1.1 Start
    Neues Spiel als Undine.
    Richtig: Startbildschirm ohne leere Texte
[x] 1.2 Handel
    Voraussetzung: Kontakt mit einem Reich
    Handel öffnen.
    Richtig: Angebote sind zu sehen
             und haben Namen

    Danach schließen.

Romulaner:
[ ] 2 Tarnung
    Reich: Romulanisches Sternenimperium
[ ] Ohne Nummer

Noch offen für später:
Irgendein freier Satz.
"""


class Text(unittest.TestCase):
    def test_points_headings_and_loose_text(self):
        points, texts = tp.parse(LIST)
        self.assertEqual([(p["no"], p["title"], p["head"], p["state"]) for p in points],
                         [("1.1", "Start", "UNDINE", tp.OPEN), ("1.2", "Handel", "UNDINE", tp.OK), ("2", "Tarnung", "Romulaner", tp.OPEN), ("", "Ohne Nummer", "Romulaner", tp.OPEN)])
        self.assertEqual((points[0]["steps"], points[0]["expect"]), ("Neues Spiel als Undine.", "Startbildschirm ohne leere Texte"))
        self.assertEqual(points[1]["steps"], "Voraussetzung: Kontakt mit einem Reich\nHandel öffnen.\nDanach schließen.")
        self.assertEqual(points[1]["expect"], "Angebote sind zu sehen\nund haben Namen")
        self.assertEqual(points[2]["empire"], "Romulanisches Sternenimperium")

    def test_nothing_gets_lost(self):
        points, texts = tp.parse(LIST)
        kept = json.dumps([points, texts], ensure_ascii=False)
        for line in LIST.splitlines():
            for word in tp.re.findall(r"\w{3,}", line):
                if word not in ("Richtig", "Reich"):
                    self.assertIn(word, kept)

    def test_what_would_be_wrong_has_its_own_section(self):
        p = tp.parse("[ ] 1 Handel\n    Öffnen.\n    Richtig: Angebote da\n             mit Namen\n    Fehler: leere Liste\n            oder Absturz\n    Notiz: x\n")[0][0]
        self.assertEqual((p["steps"], p["expect"], p["wrong"], p["note"]), ("Öffnen.", "Angebote da\nmit Namen", "leere Liste\noder Absturz", "x"))
        self.assertIn("Richtig wäre: Angebote da\nmit Namen\nFehler wäre: leere Liste\noder Absturz", tp.describe(p))

    def test_files_from_older_editors(self):
        with tempfile.TemporaryDirectory() as d:
            for enc in ("utf-8", "utf-8-sig", "cp1252", "utf-16"):
                f = Path(d) / "x.txt"
                f.write_bytes("[ ] 1 Prüfen".encode(enc))
                self.assertEqual(tp.parse(tp.read_text(f))[0][0]["title"], "Prüfen")


class Points(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "testplan.json"

    def test_reading_again_keeps_state_and_notes(self):
        plan = tp.Plan(self.file)
        self.assertEqual(plan.merge(*tp.parse(LIST)), (4, 0))
        plan.points[0].update(state=tp.BUG, note="leer")
        own = plan.add(title="Eigener")
        self.assertEqual(plan.merge(*tp.parse(LIST.replace("ohne leere Texte", "mit allen Texten"))), (0, 1))
        again = tp.Plan(self.file)
        self.assertEqual((again.points[0]["state"], again.points[0]["note"], again.points[0]["expect"]), (tp.BUG, "leer", "Startbildschirm mit allen Texten"))
        self.assertEqual(again.get(own["id"])["title"], "Eigener")

    def test_a_line_names_the_case(self):
        a, b, c = tp.parse("[ ] 1.2 Xindi\n    Neues Spiel.\n    Fall: 2026-12-25_232901\n    Mehr Text\n[ ] 2 b\n    Fall: C:\\geheim\\x.json\n[ ] 3 c\n    Fall: tritt nur manchmal auf\n")[0]
        self.assertEqual((a["linked"], a["steps"]), ("2026-12-25_232901", "Neues Spiel.\nMehr Text"))
        self.assertEqual([(x["linked"], "Fall:" in x["steps"]) for x in (b, c)], [("", True)] * 2)      # nur eine Kennung verknüpft, alles andere bleibt Text
        plan = tp.Plan(self.file)
        plan.merge([a], {})
        self.assertEqual(plan.merge(*tp.parse("[ ] 1.2 Xindi\n    Neues Spiel.\n")), (0, 1))
        self.assertEqual(tp.Plan(self.file).points[0]["linked"], "2026-12-25_232901")            # ohne die Zeile bleibt die Verknüpfung

    def test_a_list_only_sets_what_belongs_to_a_point(self):
        """Welchen Entwurf ein Punkt angelegt und was er an einem Fall geändert hat, weiß nur das Werkzeug."""
        p = tp.parse("[ ] 1 a\n    case: ../../x\n    made: y\n    turned: behoben\n    was: gemeldet\n    said: 5\n    state: ok\n")[0][0]
        self.assertEqual(({k for k in p if k in ("case", "made", "turned", "was", "said", "since")}, p["linked"], p["state"]), (set(), "", tp.OPEN))
        self.assertIn("../../x", p["steps"])

    def test_order_by_empire_and_next(self):
        plan = tp.Plan(self.file)
        a, b, c, d = (plan.add(title=t, empire=e) for t, e in (("a", "X"), ("b", ""), ("c", "Y"), ("d", "X")))
        self.assertEqual([(n, [p["title"] for p in ps]) for n, ps in plan.groups()], [("X", ["a", "d"]), ("Y", ["c"]), (tp.NO_EMPIRE, ["b"])])
        a["state"], d["state"] = tp.OK, tp.LATER
        self.assertEqual(plan.next_after(a["id"]), c["id"])                                  # auf später Gelegtes kommt zuletzt
        b["state"] = c["state"] = tp.SKIP
        self.assertEqual(plan.next_after(c["id"]), d["id"])
        d["state"] = tp.OK
        self.assertEqual(plan.next_after(a["id"]), "")

    def test_plan_from_before_is_put_right(self):
        old = {"id": "4", "no": "1", "title": "Handel", "expect": "Angebote da\nFehler: leere Liste", "state": "ok", "note": "bleibt", "case": "c1", "made": "m"}
        self.file.write_text(json.dumps({"points": [old, {"title": "b", "expect": "kein Fehler: gut"}], "texts": {}}), encoding="utf-8")
        a, b = tp.Plan(self.file).points
        self.assertEqual((a["expect"], a["wrong"], a["state"], a["note"], a["case"], a["made"], a["id"]), ("Angebote da", "leere Liste", "ok", "bleibt", "c1", "m", "4"))
        self.assertEqual((b["expect"], b["wrong"]), ("kein Fehler: gut", ""))

    def test_empire_keeps_the_headings_as_groups(self):
        plan = tp.Plan(self.file)
        plan.merge(*tp.parse("Undine, Durchgang 5\nKrieg gegen die Borg\n\nHandel:\n[ ] 1 a\nTarnung:\n[ ] 2 b\nUndine-Flotte:\n[ ] 3 c\n"))
        self.assertEqual(tp.guess(plan.points, plan.texts), "Undine")
        self.assertEqual(plan.set_empire("", "Undine"), 3)
        self.assertEqual([n for n, _ in plan.groups()], ["Undine · Handel", "Undine · Tarnung", "Undine-Flotte"])
        self.assertIn("Durchgang 5", plan.text("Undine · Handel"))
        self.assertEqual([p["no"] for _, ps in plan.groups() for p in ps], ["1", "2", "3"])
        self.assertEqual(plan.merge(*tp.parse("Handel:\n[ ] 1 a\n")), (0, 0))                 # ohne Reich in der Datei bleibt das eingetragene
        self.assertEqual(plan.points[0]["empire"], "Undine")

    def test_guess(self):
        p = tp.parse("Start:\n[ ] 1 Kontakt mit den Klingonen\n    Klingonen angreifen\n")
        self.assertEqual((tp.guess(*p), tp.guess(*p, "Testliste_Undine_5"), tp.guess(*tp.parse("[ ] 1 a\n"))), ("Klingonen", "Undine", ""))

    def test_unreadable_file_is_kept(self):
        self.file.write_text("{kaputt", encoding="utf-8")
        plan = tp.Plan(self.file)
        plan.add(title="neu")
        plan.save()
        self.assertEqual((self.file.with_name(plan.broken)).read_text(encoding="utf-8"), "{kaputt")

    def test_window_place(self):
        main, left = (0, 0, 1920, 1040, True), (-1280, 0, 0, 1024, False)
        geo = "800x600+-1200+50"
        self.assertEqual(places.place(geo, [main, left], (700, 900)), geo)
        self.assertEqual(places.place(geo, [main], (700, 900)), "800x600+560+200")               # Monitor fehlt
        self.assertEqual(places.place("", [main], (700, 900)), "700x900+610+50")
        self.assertEqual(places.place("3000x2000+-9000+0", [main], (700, 900)), "1920x1000+0+0")
        self.assertEqual(places.place(geo, [], (700, 900)), geo)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.clip, self.serial = True, 7
        saves = self.app.save_root / "undine"
        saves.mkdir(parents=True)
        with zipfile.ZipFile(saves / "autosave.sav", "w") as z:
            z.writestr("meta", 'version="Test v4.0"\nname="Undine-Reich"\ndate="2250.03.01"\n')
            z.writestr("gamestate", "x")
        for name, fn in (("clipboard_image", self.picture), ("clipboard_serial", lambda: self.serial)):
            p = mock.patch.object(tp.winhelp, name, fn)
            p.start()
            self.addCleanup(p.stop)
        self.app.show_testplan()
        self.win = self.app._testplan
        self.win.plan.merge(*tp.parse(LIST))
        self.win.fill()
        self.app.update()

    def test_the_case_of_a_point_and_the_height_of_the_note(self):
        win, app = self.win, self.app
        app.CASES.mkdir(exist_ok=True)
        (app.CASES / "2026-12-01_100001.json").write_text(json.dumps({"title": "Falle klemmt", "desc": "x", "status": "gemeldet"}), encoding="utf-8")
        app.refresh_cases()
        p, q = win.plan.points[:2]
        p["linked"], q["linked"] = "2026-12-01_100001", "2020-01-01_000000"
        win.fill()
        self.assertEqual((win.tree.set(p["id"], "case"), win.tree.set(q["id"], "case")), ("🔗 Falle klemmt", "🔗 gelöscht"))
        p["linked"] = q["linked"] = ""
        win.fill()
        self.assertEqual(win.tree.set(p["id"], "case"), "")

    # ---------- Aufteilung ----------
    def settle(self, win=None):
        win = win or self.win
        for _ in range(12):
            win.update()
        end = time.time() + 5
        while getattr(win, "_fit_job", None) and time.time() < end:      # beim Ziehen rechnet es erst, wenn es ruhig ist
            time.sleep(.01)
            win.update()
        for _ in range(6):
            win.update()

    def open_at(self, wide, high):
        """Fenster in dieser Größe. Der Bildschirm bei GitHub ist kleiner als das Fenster mindestens sein will."""
        win = self.win
        win.minsize(1, 1)
        win.geometry(f"{wide}x{high}")
        win.deiconify()
        win.show(win.plan.points[0]["id"])
        self.settle()
        return win

    def drag(self, held, by, steps=6):
        """Mit der Maus an der Grenze ziehen, in mehreren Schritten."""
        pan, at = held.pan, held.at()[0] + held.thick() // 2
        ev = lambda name, d: pan.event_generate(name, **({"x": at + d, "y": 30} if held.flat else {"x": 30, "y": at + d}))
        ev("<ButtonPress-1>", 0)
        for n in range(1, steps + 1):
            ev("<B1-Motion>", by * n // steps)
            pan.update()
        ev("<ButtonRelease-1>", by)
        self.settle()

    def all_there(self, win, why=""):
        """Jeder Teil hat seine Mindestgröße, und nichts ragt aus dem Fenster."""
        size = lambda w: w.winfo_width() if win.wide else w.winfo_height()
        self.assertGreaterEqual(size(win.upper) + 2, win._least_list(win.wide), why)
        self.assertGreaterEqual(win.txt.master.winfo_height() + 4, win._lines(win.txt, 3), why)
        self.assertGreaterEqual(win.note.master.winfo_height() + 4, win._lines(win.note, 2), why)
        end = lambda w: w.winfo_rooty() + w.winfo_height()
        for w in (*win.buttons.values(), win.btn_link):
            self.assertTrue(w.winfo_viewable(), why)
            self.assertGreaterEqual(w.winfo_height(), w.winfo_reqheight(), why)
            self.assertGreaterEqual(w.winfo_width(), w.winfo_reqwidth(), why)      # kein Wort abgeschnitten
            self.assertLessEqual(end(w), end(win) + 1, why)

    def test_nothing_vanishes_while_dragging(self):
        s = self.app.scale
        for size in ((int(560 * s), int(700 * s)), (int(1010 * s), int(700 * s))):
            win = self.open_at(*size)
            self.assertEqual(win.wide, size[0] >= 1000 * s)
            outer = win.held[win.wide]
            for held, name in ((outer, "Liste"), (win.held_note, "Notiz")):
                self.all_there(win, (size, name, "vorher"))
                before = win.held_note.at() + outer.at()
                for by in (3000, -3000):
                    self.drag(held, by)
                    self.all_there(win, (size, name, by))
                held.usual()
                held.hold()
                self.settle()
                self.assertEqual(win.held_note.at() + outer.at(), before, (size, name))

    def test_what_was_pushed_comes_back(self):
        """Grenze unter der Liste ganz nach unten und in derselben Bewegung zurück: Die Notiz ist so hoch wie vorher."""
        s = self.app.scale
        win = self.open_at(int(560 * s), int(700 * s))
        outer, high = win.held[False], win.below.winfo_height()
        at = outer.at()[0] + 3
        outer.pan.event_generate("<ButtonPress-1>", x=30, y=at)
        for to in (at + 3000, at):
            outer.pan.event_generate("<B1-Motion>", x=30, y=to)
            self.settle()
        outer.pan.event_generate("<ButtonRelease-1>", x=30, y=at)
        self.settle()
        self.assertAlmostEqual(win.below.winfo_height(), high, delta=1)
        self.assertNotIn("testplan_list", self.app.cfg)

    def test_a_broken_height_heals(self):
        """In Spocks Einstellungen stand 7, also keine Notiz."""
        app, s = self.app, self.app.scale
        win = self.open_at(int(560 * s), int(700 * s))
        usual = win.held_note.at()
        for bad in (7, 0, -5, True, "viel", None, 99999):
            app.cfg["testplan_note"] = bad
            win.held_note.hold()
            self.settle()
            self.all_there(win, bad)
            if bad != 99999:
                self.assertEqual(win.held_note.at(), usual, bad)

    def test_the_height_of_the_note_is_kept_and_a_double_click_forgets_it(self):
        app, s = self.app, self.app.scale
        win = self.open_at(int(1010 * s), int(700 * s))
        usual = win.held_note.at()
        self.drag(win.held_note, -40)
        high = win.below.winfo_height()
        self.assertLess(win.held_note.at()[0], usual[0])
        self.assertAlmostEqual(app.cfg["testplan_note"] * s, high, delta=2)
        win.close()
        app.show_testplan()
        self.win = app._testplan
        app.after(250, app.quit)                             # erst danach hat das Fenster seine Größe vom Öffnen
        app.mainloop()
        again = self.open_at(int(1010 * s), int(700 * s))
        self.assertAlmostEqual(again.below.winfo_height(), high, delta=2)
        for _ in range(2):
            again.inner.event_generate("<ButtonPress-1>", x=30, y=again.held_note.at()[0] + 3)
            again.inner.event_generate("<ButtonRelease-1>", x=30, y=again.held_note.at()[0] + 3)
        self.settle()
        self.assertEqual(again.held_note.at(), usual)
        self.assertNotIn("testplan_note", app.cfg)

    def test_dragging_the_window_measures_nothing_again(self):
        """Bei Spock hing das Fenster beim Größerziehen: Jeder Schritt maß jede Schrift neu (G291)."""
        s = self.app.scale
        win = self.open_at(int(620 * s), int(760 * s))
        fits, real = [], win._fit

        def drag(steps):
            fits.clear()
            before = tp.faces.asked
            for n in range(steps):
                win.geometry(f"{int((620 + 500 * n / steps) * s)}x{int((760 + 100 * n / steps) * s)}")
                win.update()
            self.settle()
            return tp.faces.asked - before, len(fits)
        with mock.patch.object(win, "_fit", lambda: (fits.append(1), real())):
            drag(10)                                         # danach sind alle Formen einmal dagewesen
            few, many = drag(10), drag(60)
        self.assertEqual((few[0], many[0]), (0, 0))
        self.assertLess(many[1], 60)
        self.all_there(win)

    def test_little_room(self):
        """Zuerst geben die Knöpfe nach, dann die Liste, zuletzt rollt der Rest. Verschwinden darf nichts."""
        s, seen = self.app.scale, []
        for high in (900, 700, 640, 600, 560, 500, 440, 380, 320):
            win = self.open_at(int(620 * s), int(high * s))
            for w in win.buttons.values():
                self.assertLessEqual(w.winfo_rooty() + w.winfo_height(), win.winfo_rooty() + win.winfo_height() + 1, high)
                self.assertGreaterEqual(w.winfo_height(), w.winfo_reqheight(), high)
                self.assertGreaterEqual(w.winfo_width(), w.winfo_reqwidth(), high)
            for row in win.fixed[:2]:
                for w in row.winfo_children():
                    self.assertLessEqual(w.winfo_y() + w.winfo_height(), row.winfo_height() + 1, (high, w.cget("text")))
            seen.append((high, win.few, win.flat, win.scroll.scrolls(), win.upper.winfo_height() >= win._least_list(False)))
            if win.scroll.scrolls():
                self.assertTrue(win.few or win.flat, seen)
                self.assertGreaterEqual(win.inner.winfo_height() + 2, win._least_body(), seen)
                self.assertGreater(win.scroll.winfo_height(), 20 * s, seen)
        self.assertFalse(seen[0][3], seen)
        self.assertTrue(seen[-1][3], seen)
        self.assertEqual([x[3] for x in seen], sorted(x[3] for x in seen), seen)

    def test_a_row_that_wraps_again_gets_its_height(self):
        """Schmal, breit, wieder schmal: Die zweite Zeile mit „Schließen“ war danach verschwunden."""
        s = self.app.scale
        for wide in (560, 1010, 560, 900, 540):
            win = self.open_at(int(wide * s), int(700 * s))
            for row in win.fixed[:2]:
                for w in row.winfo_children():
                    self.assertLessEqual(w.winfo_y() + w.winfo_height(), row.winfo_height() + 1, (wide, w.cget("text")))

    def test_answers_look_right_in_every_shape(self):
        win = self.open_at(int(560 * self.app.scale), int(700 * self.app.scale))
        p = win.plan.points[0]
        p["state"] = tp.SKIP
        for few, flat, want in ((False, False, "TouchOn.TButton"), (True, True, "TouchLowOn.TButton"), (True, False, "TouchOn.TButton")):
            win._buttons(few, flat)
            win.show(p["id"])
            self.assertEqual(str(win.buttons[tp.SKIP].cget("style")), want)
            self.assertEqual({str(b.cget("style")) for k, b in win.buttons.items() if k != tp.SKIP}, {want.replace("On", "")})

    def test_close_is_far_from_the_answers(self):
        win = self.open_at(int(560 * self.app.scale), int(700 * self.app.scale))
        shut = next(w for w in win.fixed[0].winfo_children() if w.cget("text") == "Schließen")
        self.assertLess(shut.winfo_rooty() + shut.winfo_height(), win.upper.winfo_rooty() + 1)
        win.note.insert("end", "noch nicht gespeichert")
        shut.invoke()
        self.assertFalse(win.winfo_exists())
        self.assertIn("noch nicht gespeichert", win.plan.points[0]["note"])

    def picture(self, target):
        if self.clip:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(b"png")
        return self.clip

    def bug(self):
        """„Nein, Fehler“ und warten, bis Bild und Spielstand da sind."""
        self.win.buttons[tp.BUG].invoke()
        cid, end = self.win.plan.get(self.win.now)["case"], time.time() + 10

        def poll():
            if "angelegt:" in self.app.var_info.get() or time.time() > end:
                self.app.quit()
            else:
                self.app.after(20, poll)
        self.app.after(20, poll)
        self.app.mainloop()
        return cid, json.loads((self.app.CASES / f"{cid}.json").read_text(encoding="utf-8"))

    # ---------- Verknüpfter Fall ----------
    def reported(self, cid="2026-12-25_232901", title="Xindi fehlen am Anfang", **more):
        self.app.CASES.mkdir(exist_ok=True)
        f = self.app.CASES / f"{cid}.json"
        f.write_text(json.dumps({"when": "2026-12-25 23:29", "title": title, "desc": "Alt", "status": cs.RETEST, "link": "https://discord.com/channels/1/2/3", "bugreport": {"vars": {"title": title, "map": "3K Map", "mod_version": "alt00000"}}} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def link(self, *points, case="2026-12-25_232901"):
        for p in points:
            p["linked"] = case
        self.win.fill(points[0]["id"])

    def test_fits_makes_the_case_light_green(self):
        win, (a, b, *_) = self.win, self.win.plan.points
        f = self.reported()
        read = lambda: json.loads(f.read_text(encoding="utf-8"))
        b["state"] = tp.OPEN
        self.link(a, b)
        win.show(a["id"])
        win.answer(tp.OK)
        self.assertEqual((read()["status"], "noch 1 anderer" in win.var_info.get()), (cs.RETEST, True))      # erst wenn alle passen
        win.show(b["id"])
        win.answer(tp.OK)
        d = read()
        self.assertEqual((d["status"], d["retested"], len(d["adds"]), d["adds"][0]["copied"]), (cs.TESTED, "aaaa1111", 1, False))
        win.show(b["id"])
        self.assertTrue(win.btn_add.winfo_manager())                                          # der Nachtrag liegt bereit
        win.answer(tp.SKIP)
        d = read()
        self.assertEqual((d["status"], "adds" in d, "retests" in d, d["retested"]), (cs.RETEST, False, False, "alt00000"))      # alles wieder wie vorher
        win.show(b["id"])
        win.answer(tp.OK)
        cs.write_fields(f, status="behoben")
        self.app.refresh_cases()
        win.show(a["id"])
        win.answer(tp.LATER)
        self.assertEqual(read()["status"], "behoben")                                         # inzwischen hat ihn jemand geändert
        self.assertEqual(len(list(self.app.CASES.glob("*.json"))), 1)

    def test_does_not_fit_opens_the_retest_instead_of_a_second_case(self):
        win, p = self.win, self.win.plan.points[0]
        f = self.reported()
        self.link(p)
        win.note.insert("1.0", "Xindi fehlen noch")
        win.answer(tp.BUG)
        w, = [x for x in self.app.winfo_children() if isinstance(x, retested.Window)]
        self.assertEqual((w.version(), w.typed(), w.rows[0].var_works.get()), ("aaaa1111", "Xindi fehlen noch", "no"))
        self.assertEqual(len(list(self.app.CASES.glob("*.json"))), 1)
        self.assertTrue(w.record())
        self.assertEqual((json.loads(f.read_text(encoding="utf-8"))["status"], p["turned"], p["was"]), ("bestätigt", "bestätigt", cs.RETEST))
        w.close()
        win.show(p["id"])
        win.answer(tp.LATER)
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["status"], cs.RETEST)
        win.show(p["id"])
        win.answer(tp.BUG)
        w, = [x for x in self.app.winfo_children() if isinstance(x, retested.Window)]
        w.another()                                                                           # doch ein anderer Fehler: wie bisher ein Entwurf
        self.assertEqual(len(list(self.app.CASES.glob("*.json"))), 2)
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["status"], cs.RETEST)

    def test_asks_before_a_new_draft_and_never_links_by_itself(self):
        win, p = self.win, self.win.plan.points[0]
        self.reported(title="Startbildschirm: Start als Undine ist leer")
        p["title"] = "Start als Undine"
        win.show(p["id"])
        self.bug()                                                                            # die Tests sagen Nein
        self.assertIn("Startbildschirm", self.dialogs[-1]["message"])
        self.assertEqual((p["linked"], len(list(self.app.CASES.glob("*.json")))), ("", 2))

    def test_choose_a_case_and_let_go(self):
        win, p = self.win, self.win.plan.points[0]
        self.reported()
        self.reported("2026-12-26_100000", "Entwurf", status="Entwurf", link="")
        d = tp.Link(win, p)
        self.assertEqual(d.tree.get_children(), ("2026-12-25_232901",))                      # nur gemeldete
        d.var.set("gibt es nicht")
        self.assertEqual((d.tree.get_children(), str(d.btn.cget("state"))), ((), "disabled"))
        d.var.set("xindi")
        d.tree.selection_set("2026-12-25_232901")
        d.save()
        self.assertEqual(tp.Plan(win.plan.file).points[0]["linked"], "2026-12-25_232901")
        self.app.update()
        self.assertIn("Xindi", win.lbl_link.cget("text"))
        tp.Link(win, p).btn_off.invoke()
        self.assertEqual(p["linked"], "")

    def test_a_list_cannot_invent_cases(self):
        self.reported()
        win = self.win
        win.take(*tp.parse("[ ] 8 a\n    Fall: 2026-12-25_232901\n[ ] 9 b\n    Fall: 2020-01-01_000000\n"))
        got = {p["no"]: p["linked"] for p in win.plan.points}
        self.assertEqual((got["8"], got["9"]), ("2026-12-25_232901", ""))
        self.assertIn("gibt es hier nicht", win.var_info.get())

    # ---------- Entwurf ----------
    def test_bug_makes_a_draft_and_leaves_the_open_case_alone(self):
        app = self.app
        app.txt_desc.insert("1.0", "offener Fall, ungespeichert")
        app.report_page.vars["title"].set("Mein Titel")
        self.win.note.insert("1.0", "Fenster ist leer")
        with mock.patch.object(app, "analyse_bug", side_effect=AssertionError), mock.patch.object(app, "start_bug_search", side_effect=AssertionError):
            cid, d = self.bug()
        rep = d["bugreport"]
        self.assertEqual((d["status"], d["desc"]), ("Entwurf", "Testpunkt 1.1 Start\nNeues Spiel als Undine.\nRichtig wäre: Startbildschirm ohne leere Texte\nIm Spiel: Fenster ist leer"))
        self.assertEqual((rep["vars"]["title"], rep["vars"]["mod_version"], rep["vars"]["empire"], rep["vars"]["year"]), ("Start", "aaaa1111", "Undine-Reich", "2250"))
        self.assertEqual((len(d["images"]), len(rep["shots"]), len(rep["saves"]), len(app.files.copies(cid))), (1, 1, 1, 2))
        self.assertTrue(d["when"])
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app.report_page.vars["title"].get(), app.images, app.report_page.saves),
                         ("offener Fall, ungespeichert", "Mein Titel", [], []))

    def test_no_second_draft_and_no_old_picture(self):
        a, _ = self.bug()
        self.win.buttons[tp.BUG].invoke()
        self.assertEqual(len(list(self.app.CASES.glob("*.json"))), 1)
        self.app.var_info.set("")
        self.win.tree.selection_set(self.win.plan.points[2]["id"])
        self.app.update()
        b, d = self.bug()
        self.assertNotEqual(a, b)
        self.assertEqual((d["images"], len(d["bugreport"]["saves"])), ([], 1))               # dasselbe Bild gehört schon zum ersten
        (self.app.CASES / f"{a}.json").unlink()
        self.assertIsNone(self.win.case_file(self.win.plan.points[0]))

    def test_without_picture_and_save(self):
        self.clip = False
        next(self.app.save_root.rglob("*.sav")).unlink()
        _, d = self.bug()
        self.assertEqual((d["images"], d["bugreport"]["saves"]), ([], []))
        self.assertIn("ohne Bild", self.win.var_info.get())

    def test_later_note_reaches_the_draft_until_it_is_rewritten(self):
        cid, _ = self.bug()
        f, win = self.app.CASES / f"{cid}.json", self.win
        read = lambda: json.loads(f.read_text(encoding="utf-8"))["desc"]
        win.note.insert("1.0", "nachgetragen")
        win.keep_note()
        self.assertTrue(read().endswith("Im Spiel: nachgetragen"))
        win.open_case()
        self.assertEqual(self.app.case_id(), cid)
        win.note.insert("end", ", mehr")
        win.keep_note()
        self.assertTrue(self.app.txt_desc.get("1.0", "end").strip().endswith("nachgetragen, mehr"))
        self.app._set_text(self.app.txt_desc, "eigener Text")
        win.note.insert("end", ", noch mehr")
        win.keep_note()
        self.assertEqual(self.app.txt_desc.get("1.0", "end").strip(), "eigener Text")

    def stored(self):
        return {p["title"]: p for p in tp.Plan(self.win.plan.file).points}

    def test_answers_are_saved_at_once_and_go_on(self):
        win = self.win
        self.assertEqual(win.name(win.plan.get(win.now)), "1.1  Start")
        win.buttons[tp.OK].invoke()
        self.app.update()
        self.assertEqual((self.stored()["Start"]["state"], win.plan.get(win.now)["title"]), (tp.OK, "Tarnung"))
        win.buttons[tp.LATER].invoke()
        self.app.update()
        self.assertEqual(win.plan.get(win.now)["title"], "Ohne Nummer")
        win.note.insert("1.0", "das ist faul")
        win.buttons[tp.BUG].invoke()
        self.app.update()
        self.assertEqual((self.stored()["Ohne Nummer"]["state"], self.stored()["Ohne Nummer"]["note"]), (tp.BUG, "das ist faul"))
        self.assertEqual(win.plan.get(win.now)["title"], "Ohne Nummer")                      # bleibt stehen, die Notiz kommt oft danach

    def test_note_stays_with_its_point(self):
        win = self.win
        first = win.now
        win.note.insert("1.0", "zu Punkt eins")
        win.tree.selection_set(win.plan.points[2]["id"])
        self.app.update()
        self.assertEqual(win.note.get("1.0", "end").strip(), "")
        self.assertEqual(self.stored()["Start"]["note"], "zu Punkt eins")
        win.tree.selection_set(first)
        self.app.update()
        self.assertEqual(win.note.get("1.0", "end").strip(), "zu Punkt eins")

    def test_heading_shows_its_text_and_cannot_be_answered(self):
        win = self.win
        row = next(i for i in win.tree.get_children() if "freier" in win.plan.texts.get(win.tree.item(i, "text"), ""))
        win.tree.selection_set(row)
        self.app.update()
        self.assertIn("Irgendein freier Satz", win.txt.get("1.0", "end"))
        self.assertEqual(str(win.buttons[tp.OK].cget("state")), "disabled")
        win.answer(tp.OK)
        self.assertEqual(self.stored()["Start"]["state"], tp.OPEN)

    def test_only_open_ones(self):
        win = self.win
        win.var_todo.set(True)
        win.todo_only()
        shown = [win.plan.get(i)["title"] for g in win.tree.get_children() for i in win.tree.get_children(g)]
        self.assertEqual(shown, ["Start", "Tarnung", "Ohne Nummer"])

    def test_type_a_point(self):
        win = self.win
        e = tp.Edit(win, None)
        e.vars["title"].set("Flotte bauen")
        e.vars["empire"].set("Undine")
        e.txt["expect"].insert("1.0", "Schiff erscheint")
        e.save()
        self.app.update()
        self.assertEqual((self.stored()["Flotte bauen"]["expect"], win.plan.get(win.now)["title"]), ("Schiff erscheint", "Flotte bauen"))
        with mock.patch.object(tp.messagebox, "askyesno", lambda *a, **k: True):
            win.remove()
        self.assertNotIn("Flotte bauen", self.stored())

    def test_empire_for_all_points_without_one(self):
        win = self.win
        d = tp.Empire(win)
        self.assertEqual((d.var.get(), d.cmb.get()), ("Romulanisches Sternenimperium", "3 Punkte ohne Reich"))
        d.var.set("Undine")
        d.save()
        self.app.update()
        self.assertEqual([p["empire"] for p in tp.Plan(win.plan.file).points], ["Undine", "Undine", "Romulanisches Sternenimperium", "Undine"])
        self.assertIn("Undine · Romulaner", [win.tree.item(i, "text") for i in win.tree.get_children()])

    def test_all_open_again_keeps_the_old_state_and_the_draft(self):
        win = self.win
        win.note.insert("1.0", "leer")
        cid, before = self.bug()
        with mock.patch.object(tp.messagebox, "askyesno", lambda *a, **k: False):
            win.reopen()
        self.assertEqual(self.stored()["Start"]["note"], "leer")
        with mock.patch.object(tp.messagebox, "askyesno", lambda *a, **k: True):
            win.reopen()
        self.app.update()
        self.assertEqual({(p["state"], p["note"], p["case"]) for p in self.stored().values()}, {(tp.OPEN, "", "")})
        kept = next(p for p in win.plan.file.parent.glob("testplan_2*.json"))
        self.assertEqual([(p["state"], p["note"], p["case"]) for p in tp.Plan(kept).points][0], (tp.BUG, "leer", cid))
        win.note.insert("1.0", "neuer Durchgang")
        win.keep_note()
        self.assertEqual(json.loads((self.app.CASES / f"{cid}.json").read_text(encoding="utf-8")), before)

    def test_nothing_is_reset_without_a_backup(self):
        win = self.win
        win.buttons[tp.OK].invoke()
        with mock.patch.object(tp.messagebox, "askyesno", lambda *a, **k: True), mock.patch.object(tp.caseflow, "write", side_effect=OSError("voll")):
            win.reopen()
        self.assertEqual((win.plan.points[0]["state"], win.lbl_saved.cget("text")), (tp.OK, "Nicht gespeichert!"))

    def test_a_file_again_and_saved_is_visible(self):
        win, f = self.win, self.app.save_root / "liste.txt"
        f.write_text(LIST, encoding="utf-8")
        win.plan.drop(win.plan.lists[0])
        win.read_file(f)
        win.note.insert("1.0", "bleibt")
        win.buttons[tp.SKIP].invoke()
        self.assertEqual(win.lbl_saved.cget("text"), time.strftime("Gespeichert um %H:%M", time.localtime(win.plan.file.stat().st_mtime)))
        f.write_text(LIST.replace("ohne leere Texte", "mit allem") + "[ ] 9 Neu\n    Reich: Undine\n", encoding="utf-8")
        with mock.patch.object(tp.messagebox, "askyesnocancel", lambda *a, **k: True):
            win.read_file(f)
        p = self.stored()
        self.assertEqual((p["Start"]["expect"], p["Start"]["note"], p["Start"]["state"], "Neu" in p), ("Startbildschirm mit allem", "bleibt", tp.SKIP, True))
        f.unlink()
        win.read_file(f)
        self.assertIn("nicht lesbar", win.var_info.get())

    def test_open_case_is_untouched_and_window_opens_once(self):
        app = self.app
        app.txt_desc.insert("1.0", "offener Fall")
        self.win.buttons[tp.OK].invoke()
        app.show_testplan()
        self.assertIs(app._testplan, self.win)
        self.assertEqual(app.txt_desc.get("1.0", "end").strip(), "offener Fall")
        self.win.close()
        app.show_testplan()
        self.assertEqual(app._testplan.plan.points[0]["state"], tp.OK)


if __name__ == "__main__":
    unittest.main()
