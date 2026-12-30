"""„Zustand für eine KI kopieren“ verrät nichts (forai.py). Start: python -m unittest discover tests"""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import forai  # noqa: E402
import role  # noqa: E402

import trouble  # noqa: E402
import troublewin  # noqa: E402
from appcase import AppCase  # noqa: E402

SECRET = ("Romulanischer Geheimtitel", "Beschreibung Zwetschge", "Warp Kartoffel", "Unsichtbarer Suchbegriff", "GeheimesDevRepo", "Eingetippte Notiz", "ghp_abcdefghij0123456789", "Testpunkt Pflaume", "Anfrage Mirabelle")


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(role.keep, {})
        app = self.app
        app.app_dir = app.CASES.parent
        app.deiconify()

    def settle(self):
        for _ in range(8):
            self.app.update()

    def full(self):
        """Überall steht etwas, das nicht hinaus darf."""
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        f = app.CASES / "2026-12-01_100001.json"
        f.write_text(json.dumps({"title": SECRET[0], "desc": SECRET[1], "terms": SECRET[3], "task": SECRET[8], "status": "gemeldet", "bugreport": {"vars": {"title": SECRET[0], "empire": SECRET[2]}, "txt": {"problem": SECRET[1]}}}), encoding="utf-8")
        app.refresh_cases()
        app._load_case(f)
        dev = app.CASES.parent / SECRET[4]
        (dev / "common").mkdir(parents=True)
        app.cfg.update(role=role.DEV, dev_root=str(dev))
        role.keep(app.cfg)
        app.show_testplan()
        plan = app._testplan
        plan.plan.add(no="1", title=SECRET[7])
        plan.fill()
        plan.note.insert("1.0", SECRET[5])
        app.var_info.set(f"Fall geladen: {SECRET[0]}")
        app.activity.note("Meldung", f"Etwas mit {SECRET[0]} {SECRET[6]}")
        (app.app_dir / "debug").mkdir(exist_ok=True)
        (app.app_dir / "debug" / "fehler.log").write_text(f'===== 2026-12-30 10:00:00 =====\nTraceback (most recent call last):\n  File "{app.app_dir}\\pages.py", line 5, in fill\nKeyError: \'x\' {SECRET[6]}\n', encoding="utf-8")
        self.settle()

    def test_nothing_of_the_user_is_in_it(self):
        app = self.app
        self.full()
        for mode in ("experte", "fortgeschritten", "anfaenger"):
            app.set_mode(mode)
            pages = [t for t in app.main.tabs() if app.main.tab(t, "state") != "hidden"] if mode != "anfaenger" else range(4)
            for page in pages:
                app.beginner.go(page) if mode == "anfaenger" else app.main.select(page)
                self.settle()
                win = troublewin.show(app, "1.0")
                win.deiconify()
                win.boxes["got"].insert("1.0", SECRET[5])
                self.settle()
                w = win.for_ai()
                text = w.text
                for word in SECRET:
                    self.assertNotIn(word, text, (mode, page))
                self.assertNotIn(str(app.app_dir), text)
                self.assertEqual(trouble.leaks(text, **troublewin.own(app)), [])
                self.assertNotIn("dev", re.sub(r"(?i)devel?oper|device", "", text.split("## Folders found")[1].split("##")[0]).lower())
                w.destroy()
                win.destroy()

    def test_what_is_in_it(self):
        app = self.app
        self.full()
        app.set_mode("experte")
        app.main.select(app.page_bug)
        self.settle()
        text = forai.state(app, "1.2.3", troublewin.own(app))
        self.assertTrue(text.startswith(forai.HEAD))
        for part in ("A.R.G.U.S. 1.2.3, level Expert, language de", "Beta: yes", "Logs: no", "Open: 🔎 Fehlersuche", "[🔎  Im Mod suchen]", "Window „Testplan“", "[✓  Ja, passt]", "KeyError", "Table with", "Columns: Art, Schlüssel"):
            self.assertIn(part, text)
        (app.CASES.parent / "da").mkdir()
        app.cfg["log_dir"] = str(app.CASES.parent / "da")
        self.assertIn("Logs: yes", forai.state(app, "1", {}))
        app.cfg["save_root"] = ""
        self.assertIn("Saves: no", forai.state(app, "1", {}))
        app.report_page.btn_step.configure(state="disabled")
        app.main.select(app.page_rep)
        self.settle()
        self.assertRegex(forai.state(app, "1", {}), r"\[[^\]]*\] \(disabled\)")

    def test_scrolled_away_is_still_in_it(self):
        """Passt die linke Spalte nicht, sind die Treffer weggerollt. Für die KI gehören sie zum Fenster."""
        app = self.app
        app.set_mode("experte")
        app.main.select(app.page_bug)
        app.minsize(1, 1)
        app.geometry("1008x480+0+0")
        app.deiconify()
        for _ in range(40):
            self.settle()
            if app.column.bar.winfo_manager():
                break
            app.column.follow()
        app.column.canvas.yview_moveto(0)
        self.settle()
        self.assertFalse(app.bug_tree.winfo_viewable())      # sonst prüft das hier nichts
        text = "\n".join(forai.plan(app))
        self.assertIn("(scrolled out of view)", text)
        self.assertIn("Columns: Art, Schlüssel", text)
        self.assertEqual(text.count("Columns: Art, Schlüssel"), 1)

    def test_seen_before_it_is_copied(self):
        app = self.app
        win = troublewin.show(app, "1.0")
        w = win.for_ai()
        with mock.patch.object(app, "copy_str") as copied:
            w.btn.invoke()
            copied.assert_called_once_with(w.text)
            copied.reset_mock()
            w.txt.configure(state="normal")
            w.txt.insert("end", "\n" + SECRET[6])
            w.btn.invoke()                                   # rutscht doch etwas durch, wird nicht kopiert
            copied.assert_not_called()
        self.assertIn("Schlüssel", str(w.lbl.cget("text")))


if __name__ == "__main__":
    unittest.main()
