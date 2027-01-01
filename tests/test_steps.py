"""Nummerierte Schritte der Fehlersuche. Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402
import bugsearch  # noqa: E402
import caseview  # noqa: E402
import look  # noqa: E402
import steps  # noqa: E402
from appcase import AppCase  # noqa: E402


class NextStep(unittest.TestCase):
    def test_order(self):
        for state, want in (((False, False, False), 1), ((True, False, False), 3), ((True, True, False), 4), ((True, True, True), 5),
                            ((True, False, False, True), 4), ((False, False, False, True), 1), ((False, True, True), 1), ((True, True, True, False, True), 6), ((True, False, False, False, True), 6), ((False, False, False, False, True), 1)):
            self.assertEqual(steps.next_step(*state), want, state)


class Way(AppCase):
    """Der Fall als ein Weg mit drei Schritten (caseview.py)."""

    def settle(self, seconds=.5):
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            time.sleep(.01)

    def rows(self) -> dict:
        return {r.key: (r.sign, r.value) for r in caseview.rows(self.app)}

    def test_both_halves_of_the_search_are_there(self):
        app = self.app
        app.set_mode("experte")
        app.deiconify()
        for size, form in (("1500x860", look.ROUND), ("1000x700", look.CLASSIC)):
            app.geometry(size)
            app.set_theme(form=form)
            for _ in range(2):                               # auch beim zweiten Mal
                app.show_step(1)
                self.settle()
                self.assertTrue(app.txt_desc.winfo_ismapped())
                self.assertFalse(app.bug_nb.winfo_ismapped() or app.bug_tree.winfo_ismapped())
                app.show_step(2)
                self.settle()
                self.assertFalse(app.txt_desc.winfo_ismapped())
                self.assertGreater(min(app.bug_tree.winfo_width(), app.bug_nb.winfo_width()), 250 * app.scale, size)
            app.show_step(3)
            self.settle()
            self.assertEqual((app.main.select(), app.case_step()), (str(app.page_rep), 3))

    def test_a_dragged_border_is_kept_between_the_steps(self):
        app = self.app
        app.set_mode("experte")
        app.deiconify()
        app.geometry("1400x800")
        app.show_step(2)
        self.settle()
        app._split = .35
        app._pan.panes_kept.soon()
        self.settle()
        was = app._pan.sashpos(0)
        app.show_step(1)
        self.settle()
        app.show_step(2)
        self.settle()
        self.assertAlmostEqual(app._pan.sashpos(0), was, delta=3)
        self.assertLess(was, app._pan.winfo_width() * .45)

    def test_the_bar_on_the_left_says_what_the_case_has(self):
        app = self.app
        app.set_mode("experte")
        app.new_case()
        self.assertEqual((self.rows()["desc"], self.rows()["hits"], self.rows()["ai"]), ((caseview.OPEN, "fehlt"), (caseview.LACKS, ""), (caseview.LACKS, "")))
        self.assertNotIn("talk", self.rows())
        app.txt_desc.insert("1.0", "Kaputt")
        app._bug_ctx_text, app.bug_hits = "x", [bugsearch.Hit("Text", k, "", "a.txt", 1, 1) for k in "ab"]
        app._last_bug_analysis, app._verdict = "### Ursache\nx", "BESTÄTIGT"
        got = self.rows()
        self.assertEqual((got["desc"], got["hits"], got["ai"]), ((caseview.THERE, ""), (caseview.THERE, "2"), (caseview.THERE, "bestätigt")))
        app.report_page.set_status("gemeldet")
        self.assertEqual((self.rows()["status"], "talk" in self.rows()), ((caseview.THERE, "gemeldet"), True))
        app._last_bug_analysis = ""
        app.set_mode("fortgeschritten")
        self.assertNotIn("ai", self.rows())

    def test_every_row_is_one_click_away(self):
        app = self.app
        app.set_mode("experte")
        app.deiconify()
        app.show_step(1)
        self.settle()
        with mock.patch.object(app, "dev_talk") as talk:
            app.report_page.set_status("gemeldet")
            for key, step in (("hits", 2), ("desc", 1), ("ai", 2), ("pics", 1), ("fields", 3), ("saves", 1), ("status", 3)):
                side = next(s for s in app.case_sides if s.winfo_ismapped())
                app.show_way()
                line = next(f for box in side.lines.values() for f in box.winfo_children() if f.key == key)
                self.assertTrue(line.bind("<Return>") and str(line.cget("takefocus")) == "1", key)      # auch ohne Maus
                line.event_generate("<ButtonRelease-1>")
                self.settle(.2)
                self.assertEqual(app.case_step(), step, key)
            caseview.go(app, "talk")
        self.assertEqual(talk.call_count, 1)

    def test_one_main_button_and_it_leads_on(self):
        app = self.app
        app.set_mode("experte")
        app.deiconify()
        for n, at, name in ((1, 1, ""), (1, 2, "Beschreiben"), (3, 1, "🔎  Im Mod suchen"), (3, 2, ""), (5, 2, "Weiter zum Bericht"), (5, 3, "")):
            app.show_step(at)
            self.assertEqual(caseview.advice(app, n)[1], name, (n, at))
            self.assertTrue(caseview.advice(app, n)[0].startswith("Als Nächstes: "))
        app.show_step(1)
        app.steps.now = 3
        app.show_way()
        with mock.patch.object(app, "start_bug_search") as search:
            app.btn_bugsearch.configure(command=app.start_bug_search)
            app.case_bar.btn.invoke()
        self.assertEqual((search.call_count, app.case_step()), (1, 2))
        app.show_way()
        self.assertEqual((str(app.btn_bugsearch.cget("style")), app.case_bar.btn.winfo_manager()), ("Accent.TButton", ""))      # nie zwei zugleich

    def test_only_in_the_case_and_not_for_beginners(self):
        app = self.app
        app.deiconify()
        for mode in ("fortgeschritten", "experte"):
            app.set_mode(mode)
            for key, page in app.areas.pages.items():
                if str(app.main.tab(page, "state")) == "hidden":
                    continue
                app.main.select(page)
                app.update()
                self.assertEqual(app.case_bar.winfo_ismapped(), areas.of(key).key == "case", key)
        app.set_mode("anfaenger")
        app.update()
        self.assertFalse(app.case_bar.winfo_ismapped())

    def test_every_name_in_the_menu(self):
        app = self.app
        app.case_bar.fill()
        m = app.case_bar.btn_more.menu
        names = [m.entrycget(i, "label") for i in range(m.index("end") + 1) if m.type(i) == "command"]
        self.assertEqual(names, ["💡 Aus diesem Fall …", "💡 Kein Fehler? Neuer Vorschlag", "ⓘ Hinweistexte zeigen oder ausblenden", "📂 Debug", "🗄 Ins Archiv verschieben …", "🗑 Verwerfen"])


if __name__ == "__main__":
    unittest.main()
