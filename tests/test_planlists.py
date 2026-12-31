"""Listen im Testplan (planlists.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import newpoint  # noqa: E402
import planlists as pl  # noqa: E402
import testplan as tp  # noqa: E402
from appcase import AppCase  # noqa: E402

UNDINE = "Handel:\nNur mit Kontakt.\n[ ] 1.1 Handel\n    Öffnen.\n    Reich: Undine\n[ ] 1.2 Krieg\n    Reich: Undine\n"
BORG = "Handel:\n[ ] 1.1 Handel\n    Reich: Borg\n"


def point(**kw):
    return {"no": "", "title": "", "empire": "", "steps": "", "expect": "", "wrong": "", "head": "", "note": "", "state": "offen"} | kw


# So sah ein Testplan bis 1.283.0 aus: alles in einer Liste
MIXED = {"points": [point(id="1", no="1.1", title="Handel", head="Handel", state="ok", note="ging", case="2026-12-01_100001", made="m", when="2026-12-02 10:00"),
                    point(id="2", no="1.2", title="Krieg", head="6. Weg A: Krieg", state="fehler", linked="2026-12-01_100002", was="gemeldet", turned="bestätigt", said="k"),
                    point(id="3", title="STH_a.1 (Event, geändert)", head="Workshop → Beta 1246eb5e", steps="Von x zu y", state="später"),
                    point(id="4", title="STH_b (Skript, neu)", head="Workshop → Beta 1246eb5e"),
                    point(id="5", no="1", title="Jump Drive", head="Plan 82: Sammlung der Tests", plan="82", state="ok", pooled="ok "),
                    point(id="6", title="Meiner", note="nur für mich", state="nicht")],
         "texts": {"Handel": "Nur mit Kontakt.", "Noch offen": "Ein freier Satz.", "Plan 82: Sammlung der Tests": "Worum es geht"}}
KEEP = ("id", "no", "title", "empire", "steps", "expect", "wrong", "head", "note", "state", "when", "case", "made", "plan", "linked", "was", "turned", "since", "said", "pooled")


class Model(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "testplan.json"

    def names(self, plan):
        return {x["name"]: [p["id"] for p in plan.inside(x)] for x in plan.lists}

    def test_a_plan_from_before_loses_nothing(self):
        raw = json.dumps(MIXED, ensure_ascii=False)
        self.file.write_text(raw, encoding="utf-8")
        plan = tp.Plan(self.file)
        self.assertEqual(self.names(plan), {"Bisherige Liste": ["1", "2"], "Workshop → Beta 1246eb5e": ["3", "4"], "#82 Sammlung der Tests": ["5"], "Eigene Punkte": ["6"]})
        self.assertTrue(all(x["on"] for x in plan.lists))                                      # niemand muss etwas suchen
        self.assertEqual(self.file.read_text(encoding="utf-8"), raw)                           # ansehen allein ändert nichts
        plan.save()
        plan.save()
        kept, = self.file.parent.glob("testplan_vor_listen_*.json")
        self.assertEqual(kept.read_text(encoding="utf-8"), raw)
        again = tp.Plan(self.file)
        self.assertEqual([[p[k] for k in KEEP] for p in again.points], [[p.get(k, "") for k in KEEP] for p in MIXED["points"]])
        self.assertEqual((again.texts, self.names(again)), (MIXED["texts"], self.names(plan)))
        self.assertEqual(len(list(self.file.parent.glob("testplan_vor_listen_*.json"))), 1)

    def test_nothing_changes_without_the_copy(self):
        raw = json.dumps(MIXED)
        self.file.write_text(raw, encoding="utf-8")
        plan = tp.Plan(self.file)
        with mock.patch.object(Path, "write_bytes", side_effect=OSError("voll")), self.assertRaises(OSError):
            plan.save()
        self.assertEqual(self.file.read_text(encoding="utf-8"), raw)

    def test_reading_the_old_file_again_takes_its_points_along(self):
        """Wer seine Datei nach der Umstellung neu einliest, soll nicht jeden Punkt doppelt haben."""
        self.file.write_text(json.dumps(MIXED), encoding="utf-8")
        plan = tp.Plan(self.file)
        into = plan.make(pl.FILE, "Undine.txt", "Undine")
        points, texts = tp.parse("Handel:\nNur mit Kontakt.\n[ ] 1.1 Handel\n6. Weg A: Krieg:\n[ ] 1.2 Krieg\n[ ] 1.3 Neu\nNoch offen:\nEin freier Satz.\n")
        self.assertEqual(plan.merge(points, texts, into)[0], 1)
        self.assertEqual((len(plan.points), plan.points[0]["state"], plan.points[0]["note"], plan.points[1]["linked"]), (7, "ok", "ging", "2026-12-01_100002"))
        self.assertEqual(self.names(plan)["Undine"], ["1", "2", "7"])
        self.assertNotIn("Bisherige Liste", self.names(plan))
        self.assertEqual(self.names(plan)["Eigene Punkte"], ["6"])

    def test_the_same_point_in_two_lists_stays_apart(self):
        plan = tp.Plan(self.file)
        a = plan.make(pl.FILE, "undine.txt", "Undine")
        self.assertEqual(plan.merge(*tp.parse(UNDINE), a), (2, 0))
        b = plan.make(pl.FILE, "borg.txt", "Die anderen")
        self.assertEqual(plan.merge(*tp.parse(BORG), b), (1, 0))
        plan.inside(a)[0]["state"] = tp.OK
        self.assertEqual(plan.merge(*tp.parse(BORG), b), (0, 0))
        self.assertEqual([p["state"] for p in plan.inside(b)], [tp.OPEN])
        self.assertEqual([n for n, _ in plan.groups()], ["Undine · Handel", "Die anderen · Borg · Handel"])
        self.assertEqual((plan.text("Undine · Handel"), plan.text("Die anderen · Borg · Handel")), ("Nur mit Kontakt.", ""))
        b["on"] = False
        self.assertEqual([n for n, _ in plan.groups()], ["Undine · Handel"])                   # eine allein braucht ihren Namen nicht

    def test_unticked_points_are_left_alone(self):
        plan = tp.Plan(self.file)
        plan.merge(*tp.parse(UNDINE), plan.make(pl.FILE, "undine.txt"))
        b = plan.make(pl.FILE, "borg.txt")
        plan.merge(*tp.parse(BORG), b)
        for p in plan.points:
            p.update(state=tp.LATER, note="x")
        b["on"] = False
        self.assertEqual(plan.set_empire("Undine", "Voth"), 2)
        kept = plan.reopen()
        self.assertEqual([(p["state"], p["note"]) for p in plan.points], [(tp.OPEN, "")] * 2 + [(tp.LATER, "x")])
        self.assertEqual({p["note"] for p in tp.Plan(self.file.with_name(kept)).points}, {"x"})
        self.assertEqual(plan.next_after(""), plan.points[0]["id"])
        plan.points[0]["state"] = plan.points[1]["state"] = tp.OK
        self.assertEqual(plan.next_after(""), "")                                             # der offene in der anderen Liste zählt nicht

    def test_a_damaged_list_hides_no_point(self):
        self.file.write_text(json.dumps({"points": [point(title="a", list="9")], "lists": [{"id": "1", "kind": "unsinn", "name": "x"}]}), encoding="utf-8")
        plan = tp.Plan(self.file)
        self.assertEqual([p["title"] for p in plan.active()], ["a"])

    def test_names_never_repeat_and_empty_lists_go(self):
        plan = tp.Plan(self.file)
        a, b = plan.make(pl.FILE, "a/x.txt", "Undine"), plan.make(pl.FILE, "y.txt", "undine")
        self.assertEqual((a["name"], b["name"], plan.free("Undine", a)), ("Undine", "undine (2)", "Undine"))
        plan.save()
        self.assertEqual(plan.lists, [])


class Folder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / pl.FOLDER
        self.file = self.root / "liste.txt"

    def test_a_copy_comes_in_and_nothing_is_overwritten(self):
        no = mock.Mock(side_effect=AssertionError)
        self.file.write_text("a", encoding="utf-8")
        got = pl.bring(self.folder, self.file, no)
        self.assertEqual((got, got.read_text(), self.file.exists()), (self.folder / "liste.txt", "a", True))
        self.assertEqual(pl.bring(self.folder, self.file, no), got)                            # derselbe Inhalt: keine Frage
        self.assertEqual(pl.bring(self.folder, got, no), got)
        self.file.write_text("bb", encoding="utf-8")
        self.assertIsNone(pl.bring(self.folder, self.file, lambda name: None))
        self.assertEqual(got.read_text(), "a")
        other = pl.bring(self.folder, self.file, lambda name: False)
        self.assertEqual((other.name, got.read_text()), ("liste (2).txt", "a"))
        self.assertEqual(pl.bring(self.folder, self.file, lambda name: True), got)
        aside, = (self.folder / pl.ASIDE).iterdir()
        self.assertEqual((got.read_text(), aside.read_text()), ("bb", "a"))
        self.assertEqual([f.name for f in pl.files(self.folder)], ["liste (2).txt", "liste.txt"])      # „_alt“ steht nicht in der Übersicht

    def test_only_lists_count(self):
        self.folder.mkdir()
        for n in ("b.MD", "a.txt", "bild.png"):
            (self.folder / n).write_text("x", encoding="utf-8")
        self.assertEqual([f.name for f in pl.files(self.folder)], ["a.txt", "b.MD"])
        self.assertEqual((pl.files(self.root / "gibt es nicht"), pl.mark(self.root / "nichts"), pl.nice("Undine_Beta__f97.txt")), ([], "", "Undine Beta f97"))


class Overview(AppCase):
    def setUp(self):
        super().setUp()
        self.fill_folder()

    def fill_folder(self):
        self.root = self.app.CASES.parent
        self.folder = self.root / pl.FOLDER
        self.folder.mkdir()
        (self.folder / "Undine.txt").write_text(UNDINE, encoding="utf-8")
        (self.folder / "Borg.txt").write_text(BORG, encoding="utf-8")
        self.win = tp.Window(self.app, tp.Plan(self.root / "testplan.json"))
        self.app._testplan = self.win
        self.panel = self.win.panel
        self.app.update()

    def settle(self):
        for _ in range(12):
            self.win.update()
        end = time.time() + 5
        while self.win._fit_job and time.time() < end:       # beim Ziehen rechnet es erst, wenn es ruhig ist
            time.sleep(.01)
            self.win.update()
        for _ in range(6):
            self.win.update()

    def open_at(self, wide, high):
        s = self.app.scale
        self.win.minsize(1, 1)
        self.win.maxsize(6000, 6000)                         # der Bildschirm bei GitHub ist klein
        self.win.geometry(f"{int(wide * s)}x{int(high * s)}")
        self.win.deiconify()
        self.settle()
        self.panel.show(self.win.btn_lists)
        self.settle()

    def tap(self, row, col="name"):
        x, y, w, h = self.panel.tree.bbox(row, col)
        for seq in ("<ButtonPress-1>", "<ButtonRelease-1>"):
            self.panel.tree.event_generate(seq, x=x + w // 2, y=y + h // 2)
        self.app.update()

    def both(self):
        for n in ("Borg", "Undine"):
            self.win.read_file(self.folder / f"{n}.txt")
        for w in self.win.winfo_children():
            if isinstance(w, tp.Empire):
                w.destroy()
        self.app.update()
        return [self.win.plan.find(pl.FILE, f"{n}.txt") for n in ("Borg", "Undine")]

    def titles(self):
        t = self.win.tree
        return [t.set(i, "title").strip() for g in t.get_children() for i in t.get_children(g)]

    def test_a_tap_reads_shows_and_hides(self):
        self.open_at(700, 900)
        t = self.panel.tree
        self.assertEqual(t.get_children(), ("file:Borg.txt", "file:Undine.txt"))
        self.assertTrue(self.panel.winfo_viewable())
        self.tap("file:Undine.txt")
        x = self.win.plan.find(pl.FILE, "Undine.txt")
        self.assertEqual((self.titles(), x["on"]), (["1.1  Handel", "1.2  Krieg"], True))
        self.win.note.insert("1.0", "halb getippt")
        self.tap(x["id"], "n")                                                                 # irgendwo auf der Zeile
        self.assertEqual((self.titles(), x["on"], self.win.now), ([], False, ""))
        self.assertIn("angehakt", self.win.var_info.get())
        self.tap(x["id"])
        self.assertEqual((self.titles()[0], self.win.plan.points[0]["note"]), ("1.1  Handel", "halb getippt"))
        self.assertTrue(tp.Plan(self.win.plan.file).lists[0]["on"])
        self.tap(x["id"])
        self.assertFalse(tp.Plan(self.win.plan.file).lists[0]["on"])                           # wird gemerkt

    def test_swiping_ticks_nothing_and_two_quick_taps_count_twice(self):
        borg, undine = self.both()
        self.open_at(700, 900)
        t = self.panel.tree
        x, y, w, h = t.bbox(borg["id"], "name")
        t.event_generate("<ButtonPress-1>", x=x + 20, y=y + h // 2)
        for n in range(1, 5):
            t.event_generate("<B1-Motion>", x=x + 20, y=y + h // 2 + n * h // 3)
        t.event_generate("<ButtonRelease-1>", x=x + 20, y=y + h // 2 + 2 * h)
        self.app.update()
        self.assertTrue(borg["on"] and undine["on"])
        for at in (1000, 1050, 1100, 1150):
            t.event_generate("<ButtonPress-1>" if at % 100 == 0 else "<ButtonRelease-1>", x=x + 20, y=y + h // 2, time=at)
        self.app.update()
        self.assertTrue(borg["on"])
        self.assertGreaterEqual(h, int(36 * self.app.scale))

    def test_a_changed_file_says_so_and_is_read_with_one_tap(self):
        borg, undine = self.both()
        self.open_at(700, 900)
        self.win.plan.inside(undine)[0].update(state=tp.OK, note="bleibt")
        (self.folder / "Undine.txt").write_text(UNDINE + "[ ] 1.3 Neu\n    Reich: Undine\n", encoding="utf-8")
        self.panel.look_again()
        self.app.update()
        self.assertIn("neuer Stand", self.panel.tree.set(undine["id"], "n"))
        self.tap(undine["id"], "n")
        self.assertEqual((undine["on"], self.panel.tree.set(undine["id"], "n"), self.win.plan.inside(undine)[0]["note"]), (True, "1 von 3", "bleibt"))

    def test_from_elsewhere_the_file_is_copied_and_the_dialog_starts_in_the_folder(self):
        self.app.save_root.mkdir(exist_ok=True)
        f = self.app.save_root / "Voth.txt"
        f.write_text("[ ] 1 Kontakt\n    Reich: Voth\n", encoding="utf-8")
        with mock.patch.object(tp.filedialog, "askopenfilename", return_value=str(f)) as ask:
            self.win.choose_file()
        self.assertEqual(ask.call_args.kwargs["initialdir"], str(self.folder))
        self.assertEqual((f.exists(), (self.folder / "Voth.txt").read_bytes()), (True, f.read_bytes()))
        self.assertEqual(self.win.plan.lists[0]["name"], "Voth")

    def test_the_last_file_from_before_waits_in_the_folder(self):
        self.app.save_root.mkdir(exist_ok=True)
        f = self.app.save_root / "Alt.txt"
        f.write_text(UNDINE, encoding="utf-8")
        self.win.close()
        self.app.cfg["testplan_file"] = str(f)
        self.win = tp.Window(self.app, tp.Plan(self.root / "testplan.json"))
        self.assertIn("file:Alt.txt", self.win.panel.tree.get_children())
        self.assertNotIn("testplan_file", self.app.cfg)

    def test_rename_and_remove(self):
        borg, undine = self.both()
        self.win.plan.inside(borg)[0]["note"] = "weg"
        self.win.fill()
        self.app.update()
        with mock.patch.object(tp.simpledialog, "askstring", return_value="  Undine "):
            self.win.rename_list(borg)
        self.assertEqual(borg["name"], "Undine (2)")
        with mock.patch.object(tp.messagebox, "askyesno", return_value=False) as ask:
            self.win.remove_list(borg)
        self.assertIn("Betroffen: 1", ask.call_args.args[1])
        self.assertEqual(len(self.win.plan.lists), 2)
        with mock.patch.object(tp.messagebox, "askyesno", return_value=True):
            self.win.remove_list(borg)
        self.assertEqual([p["empire"] for p in self.win.plan.points], ["Undine", "Undine"])
        kept, = self.root.glob("testplan_2*.json")
        self.assertIn("weg", [p["note"] for p in tp.Plan(kept).points])
        self.assertIn("file:Borg.txt", self.panel.tree.get_children())                         # die Datei selbst bleibt
        self.panel.tree.selection_set(undine["id"])
        self.app.update()
        self.assertEqual(str(self.panel.btn_more.cget("state")), "normal")
        self.panel.fill_menu(self.panel.btn_more.menu)
        self.assertEqual(self.panel.btn_more.menu.index("end"), 2)

    def test_all_open_again_names_the_lists(self):
        borg, undine = self.both()
        for p in self.win.plan.points:
            p["state"] = tp.OK
        borg["on"] = False
        with mock.patch.object(tp.messagebox, "askyesno", return_value=True) as ask:
            self.win.reopen()
        self.assertIn("• Undine", ask.call_args.args[1])
        self.assertNotIn("Borg", ask.call_args.args[1])
        self.assertEqual({p["empire"]: p["state"] for p in self.win.plan.points}, {"Borg": tp.OK, "Undine": tp.OPEN})

    def test_own_points_and_points_for_others_cannot_be_mixed_up(self):
        borg, undine = self.both()
        win = self.win
        self.assertEqual((win.btn_own.cget("text"), win.btn_give.cget("text")), ("＋ Eigener Punkt", "🌐 Punkt für andere Tester …"))
        borg["on"] = False
        e = tp.Edit(win, None)
        self.assertEqual((e.cmb.get(), list(e.cmb.cget("values"))), ("Eigene Punkte", ["Eigene Punkte", "Borg", "Undine"]))
        e.cmb.current(1)
        e.vars["title"].set("Kubus bauen")
        e.txt["steps"].insert("1.0", "Build a cube.")
        e.txt["expect"].insert("1.0", "It appears")
        e.save()
        self.assertEqual(([p["title"] for p in win.plan.inside(borg)], borg["on"]), (["Handel", "Kubus bauen"], True))
        e = tp.Edit(win, None)
        e.vars["title"].set("Nur meiner")
        e.save()
        self.assertEqual([p["title"] for p in win.plan.inside(win.plan.find(pl.OWN))], ["Nur meiner"])
        with mock.patch.object(newpoint.Window, "load"):
            m = tk.Menu(win, tearoff=False)
            win._menu(m, win.plan.inside(borg)[1]["id"])
            m.invoke(0)
            w, = [x for x in win.winfo_children() if isinstance(x, newpoint.Window)]
            self.assertEqual((w.var_title.get(), w.txt.get("1.0", "end").strip(), w.var_expect.get()), ("Kubus bauen", "Build a cube.", "It appears"))
            w.txt.delete("1.0", "end")
            w.var_expect.set("")
            w.close()
        p = win.plan.add(title="Vom Team", plan="82", head="Plan 82: x")
        m = tk.Menu(win, tearoff=False)
        win._menu(m, p["id"])
        self.assertIsNone(m.index("end"))                                                      # der ist schon bei allen

    def test_the_choice_opens_over_the_table_and_stays_until_done(self):
        borg, undine = self.both()
        win, p = self.win, self.panel
        self.assertEqual((p.open, win.btn_lists.cget("text")), (False, "📋 2 von 2 Listen · Borg, Undine  ▾"))
        self.open_at(700, 900)
        self.assertTrue(p.winfo_viewable())
        self.tap(borg["id"])
        self.assertTrue(p.open and p.winfo_viewable())                                         # bleibt beim Anhaken offen
        self.assertEqual(win.btn_lists.cget("text"), "📋 1 von 2 Listen · Undine  ▾")
        next(b for b in p.bar.winfo_children() if b.cget("text") == "Fertig").invoke()
        self.settle()
        self.assertFalse(p.open or p.winfo_viewable())
        win.btn_lists.invoke()
        self.settle()
        win.note.event_generate("<ButtonPress-1>", x=5, y=5)                                    # daneben
        self.assertFalse(p.open)
        p.show(win.btn_lists)
        p.tree.focus_force()
        self.app.update()
        p.tree.event_generate("<Escape>")
        self.app.update()
        self.assertEqual((p.open, win.winfo_exists()), (False, 1))                              # Esc schließt erst die Auswahl, nicht das Fenster

    def test_all_none_and_a_search_with_many(self):
        self.both()
        win, p = self.win, self.panel
        p.all(False)
        self.assertEqual((self.titles(), len(win.plan.points)), ([], 3))
        p.all(True)
        self.assertEqual(len(self.titles()), 3)
        self.assertFalse(p.find.winfo_manager())
        for n in range(8):
            win.plan.add(title=f"Punkt {n}", plan=str(n), head=f"Plan {n}: Ein sehr langer Name für einen Testplan, Nummer {n}")
        win.save()
        win.fill()
        self.open_at(700, 900)
        self.assertTrue(p.find.winfo_manager())
        p.var.set("nummer 3")
        self.assertEqual(len(p.tree.get_children()), 1)
        p.var.set("")
        self.assertIn("+", win.btn_lists.cget("text"))                                          # nicht alle Namen passen hin
        self.assertLessEqual(p.winfo_y() + p.winfo_height(), win.winfo_height())
        row = win.plan.lists[-1]["id"]
        p.tree.see(row)
        self.app.update()
        x, y, w, h = p.tree.bbox(row, "name")
        p._over(mock.Mock(x=x + 5, y=y + 5))
        self.assertIn("Nummer 7", p._tip.text)                                                  # der ganze Name im Hinweis

    def test_the_state_of_a_point_is_never_cut_off(self):
        self.both()
        win = self.win
        for wide in (1500, 700, 1500, 1010, 560):
            self.open_at(wide, 700)
            self.panel.shut()
            self.settle()
            used = sum(int(win.tree.column(c, "width")) for c in win.tree["displaycolumns"])
            self.assertLessEqual(used, win.tree.winfo_width() + 2, wide)
            self.assertGreaterEqual(int(win.tree.column("state", "width")), int(130 * self.app.scale) - 1)

    def drag(self, held, by):
        pan, at = held.pan, held.at()[0] + held.thick() // 2
        ev = lambda name, d: pan.event_generate(name, **({"x": at + d, "y": 30} if held.flat else {"x": 30, "y": at + d}))
        ev("<ButtonPress-1>", 0)
        for n in range(1, 7):
            ev("<B1-Motion>", by * n // 6)
            pan.update()
        ev("<ButtonRelease-1>", by)
        self.settle()

    def test_the_choice_fits_into_every_window(self):
        """Schmal und breit: nichts ragt hinaus, und die Grenze darunter hält."""
        self.both()
        win, s, p = self.win, self.app.scale, self.panel
        for size in ((560, 860), (980, 720), (1500, 800)):
            self.open_at(*size)
            for w in (*p.bar.winfo_children(), p.tree):
                self.assertTrue(w.winfo_viewable(), size)
                self.assertLessEqual(w.winfo_rooty() + w.winfo_height(), win.winfo_rooty() + win.winfo_height() + 1, size)
                self.assertLessEqual(w.winfo_rootx() + w.winfo_width(), win.winfo_rootx() + win.winfo_width() + 1, size)
            p.shut()
            held = win.held[win.wide]
            self.assertGreaterEqual(held.thick(), int(20 * s))                                  # mit dem Finger zu greifen
            for by in (3000, -3000):
                self.drag(held, by)
                self.assertGreaterEqual(win.tree.master.winfo_height(), 1.5 * win._row(), (size, by))
                self.assertGreaterEqual(win.scroll.winfo_height(), int(60 * s), (size, by))


class Large(AppCase):
    """Vergrößerung 2,472 wie bei Spock."""

    def setUp(self):
        def start(app):
            app.tk.call("tk", "scaling", 2.472 * 96 / 72)
            app.natural, app.zoom = 2.472, 100
            return 2.472
        with mock.patch.object(gui.zoom, "start", start):
            super().setUp()
        self.addCleanup(lambda: self.app.tk.call("tk", "scaling", gui.zoom._natural[0] if gui.zoom._natural else 1.333))      # erst jetzt: läuft vor dem Schließen des Werkzeugs
        Overview.fill_folder(self)
        self.assertEqual(self.app.scale, 2.472)

    settle, open_at, both, drag = Overview.settle, Overview.open_at, Overview.both, Overview.drag
    test_the_choice_fits_into_every_window = Overview.test_the_choice_fits_into_every_window


if __name__ == "__main__":
    unittest.main()
