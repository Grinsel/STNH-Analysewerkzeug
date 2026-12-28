"""Weiterarbeiten, während MIDAS läuft: Belegt ist nur die KI. Kein Test fragt eine echte. Start: python -m unittest discover tests"""
import json
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import sweep  # noqa: E402
import test_sweep  # noqa: E402


class Beside(test_sweep.InTheTool):
    """Die nachgestellte KI antwortet erst, wenn der Test es erlaubt."""

    def setUp(self):
        super().setUp()
        self.go, quick = threading.Event(), self.answer
        self.addCleanup(self.go.set)
        self.answer = lambda p: self.go.wait(30) and quick(p)
        self.ids = []
        for n in range(3):
            self.app.new_case()
            self.app.txt_desc.insert("1.0", f"Fall Nummer {n}")
            self.app.save_case()
            self.ids.append(self.app.case_id())
        self.app.new_case()
        self.app.refresh_cases()
        self.app.cases_page.fill()

    def file(self, cid: str) -> Path:
        return self.app.CASES / f"{cid}.json"

    def desc(self, cid: str) -> str:
        return json.loads(self.file(cid).read_text(encoding="utf-8"))["desc"]

    def start(self):
        """MIDAS läuft und wartet auf die erste Antwort."""
        self.win.run_ai()
        self.assertTrue(self.app._busy and not self.app.locked)
        end = time.time() + 30

        def poll():
            self.app.after(10, poll) if not (self.asked and " von " in self.app.btn_side.cget("text")) and time.time() < end else self.app.quit()
        self.app.after(0, poll)
        self.app.mainloop()                                                                   # der Hintergrund fragt Tk, das geht nur so
        self.assertTrue(self.asked, "die KI wurde nicht gefragt")

    def finish(self):
        self.go.set()
        self.wait()

    def test_cases_stay_usable_and_nothing_gets_mixed_up(self):
        app = self.app
        self.start()
        for n, cid in enumerate(self.ids):
            app.cases_page.tree.selection_set(cid)
            app.cases_page.open_case()
            self.assertEqual(app.case_id(create=False), cid)
            app.txt_desc.insert("end-1c", f", ergänzt {n}")
            app.var_complex.set(n == 1)
            app.save_case()
        app.new_case()
        with mock.patch.object(gui.winhelp, "recycle", lambda paths: [Path(p).unlink(missing_ok=True) for p in paths if Path(p).is_file()] or True):
            app.delete_cases([c for c in app.known_cases if c.id == self.ids[2]])
        self.assertTrue(app._busy and app._beside)                                           # der Lauf geht weiter
        self.finish()
        self.assertEqual([self.desc(c) for c in self.ids[:2]], ["Fall Nummer 0, ergänzt 0", "Fall Nummer 1, ergänzt 1"])
        self.assertFalse(self.file(self.ids[2]).exists())
        self.assertEqual(len(self.win.state_.items), self.win.state_.total)
        self.assertEqual((app._beside, app._busy, self.errors), (None, False, []))
        for cid in self.ids[:2]:
            self.assertFalse(json.loads(self.file(cid).read_text(encoding="utf-8")).get("analysis"))

    def test_a_second_question_is_refused_with_the_reason(self):
        app = self.app
        self.start()
        app.txt_desc.insert("1.0", "Ein Fehler")
        n, run = len(self.asked), app._run
        for act in (lambda: app.analyse_bug("ollama"), app.start_bug_search, app.report_page.translate, app.find_similar, app.start_scan, lambda: app.may_ask("claude"), app._ask_key):
            app.var_info.set("")
            app.report_page.txt["problem"].insert("1.0", "Das ist kaputt")
            act()
            self.assertIn("MIDAS", app.var_info.get(), act)
        self.assertEqual((len(self.asked), app._run is run, app._paid), (n, True, set()))
        app.var_info.set("")
        app.btn_bugsearch.event_generate("<Button-1>")
        app.update()
        self.assertIn("MIDAS", app.var_info.get())                                           # auch der gesperrte Knopf antwortet
        self.assertFalse(app.set_folder("mod_root", str(app.app_dir)))
        self.finish()

    def test_other_work_does_not_end_the_run(self):
        app = self.app
        self.start()
        app._set_busy(False, "Etwas anderes ist fertig.")
        self.assertTrue(app._busy and app._beside)
        self.assertEqual(app.var_info.get(), "Etwas anderes ist fertig.")
        app._on_info("Zwischenmeldung")
        self.assertEqual(app.var_info.get(), "Etwas anderes ist fertig.")
        self.assertRegex(app.btn_side.cget("text"), r"^MIDAS: \d+ von \d+$")
        self.assertTrue(app.btn_side.winfo_manager())
        self.assertEqual((app.btn_side.master, app.btn_marked.cget("text")), (app.btn_cancel.master, "＋ Neuer Fall aus Markierung"))      # bis 1.183.0 hießen beide gleich
        self.finish()
        self.assertFalse(app.btn_side.winfo_manager())

    def test_the_folders_of_the_run_stay(self):
        """Ein anderer Fall legt inzwischen seine Ordner bereit: Sie dürfen nicht in den Lauf geraten."""
        app = self.app
        self.start()
        app._ai_case, app._extra_dirs = self.ids[0], ["C:/anderer/Fall"]
        self.assertEqual(app._run_of, ("", []))
        self.finish()

    def test_cancel_says_what_it_cancels_and_keeps_the_finished(self):
        app = self.app
        self.start()
        self.assertIn("MIDAS", app.btn_cancel.cget("text"))
        app.cancel()
        self.assertIn("MIDAS", app.var_info.get())
        self.assertEqual((app._busy, app._beside, app.btn_cancel.cget("text")), (False, None, "⏹ Abbrechen"))
        self.assertIn("Abgebrochen", self.win.var_state.get())
        self.go.set()
        self.win.run_ai()
        self.wait()
        self.assertEqual(len(self.win.state_.items), self.win.state_.total)

    def test_a_late_answer_of_the_cancelled_run_counts_no_more(self):
        """Die Antwort der abgebrochenen Anfrage kommt erst, wenn schon der nächste Lauf arbeitet."""
        app, late, quick = self.app, threading.Event(), self.answer
        self.start()
        app.cancel()
        self.answer = lambda p: late.wait(30) and quick(p)                                    # der neue Lauf wartet, der alte bekommt jetzt seine Antwort
        self.win.run_ai()
        self.go.set()
        end = time.time() + 1
        while time.time() < end:
            app.update()
            time.sleep(.01)
        self.assertEqual((len(self.win.state_.items), app._busy), (0, True))
        late.set()
        self.wait()
        self.assertEqual((len(self.win.state_.items), self.errors), (self.win.state_.total, []))

    def test_new_cases_are_noticed(self):
        app = self.app
        app.main.select(app.page_cases)
        self.start()
        new = json.loads(self.file(self.ids[0]).read_text(encoding="utf-8"))
        (app.CASES / "2026-01-01_000000.json").write_text(json.dumps(new), encoding="utf-8")
        self.assertTrue(app.look_for_cases())
        self.finish()


for _name in [n for n in dir(test_sweep.InTheTool) if n.startswith("test_")]:                # die laufen schon in test_sweep.py
    setattr(Beside, _name, None)


if __name__ == "__main__":
    unittest.main()
