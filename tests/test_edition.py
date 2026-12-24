"""Umschalten zwischen Beta und öffentlicher Fassung: Version und Fassung müssen zusammenpassen. Start: python -m unittest discover tests"""
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gui  # noqa: E402
import locate  # noqa: E402


class SwitchEdition(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.mods = {}
        for ed, folder, version in ((locate.BETA, base / "mod" / "beta", "aaaa1111"),
                                    (locate.PUBLIC, base / "workshop" / "content" / "281990" / "688086068", "bbbb2222")):
            (folder / "localisation").mkdir(parents=True)
            (folder / "interface").mkdir()
            (folder / "interface" / "frontend.gui").write_text(f'name = "stnh_version" text = "{version}"', encoding="utf-8")
            self.mods[ed] = str(folder)
            self.assertEqual(locate.edition(folder), ed)
        cfg = {k: str(base / k) for k in ("game_root", "log_dir", "save_root")}
        cfg |= {"mod_root": self.mods[locate.BETA], "mod_beta": self.mods[locate.BETA], "mod_public": self.mods[locate.PUBLIC],
                "mode": "experte", "last_mod_version": "aaaa1111", "last_mod_version_public": "bbbb2222"}
        for target, name, value in ((gui, "APP_DIR", base), (gui, "CONFIG_FILE", base / "e.json"), (gui.App, "CASES", base / "faelle"),
                                    (gui.App, "SUGGESTIONS", base / "vorschlaege"), (gui.App, "refresh_engines", lambda s: None),
                                    (gui.App, "state", lambda s, *a: "normal"), (gui.locate, "settings", lambda c: {}),
                                    (gui.locate, "editions", lambda d: {})):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        real = gui.load_config()
        with mock.patch.object(gui, "load_config", lambda: real | cfg):
            try:
                self.app = gui.App()
            except tk.TclError as exc:
                self.skipTest(f"keine Oberfläche: {exc}")
        self.addCleanup(self.app.destroy)
        self.app.withdraw()
        self.app._first_version()

    def shown(self) -> tuple[str, str]:
        r = self.app.report_page
        return r.vars["mod_version"].get(), r.edition

    def test_empty_case_takes_version_of_chosen_edition(self):
        self.assertEqual(self.shown(), ("aaaa1111", locate.BETA))
        for ed, version in ((locate.PUBLIC, "bbbb2222"), (locate.BETA, "aaaa1111")):
            self.app.var_info.set("")
            self.assertTrue(self.app.set_edition(ed))
            self.assertEqual(self.shown(), (version, ed))
            self.assertEqual(self.app.version, version)
            self.assertEqual(self.app.var_info.get(), "")            # keine Meldung über eine angeblich neue Version
        self.assertEqual((self.app.cfg["last_mod_version"], self.app.cfg["last_mod_version_public"]), ("aaaa1111", "bbbb2222"))

    def test_id_without_content_is_no_case(self):
        self.app.case_id()
        self.app.set_edition(locate.PUBLIC)
        self.assertEqual(self.shown(), ("bbbb2222", locate.PUBLIC))

    def test_started_case_keeps_both(self):
        self.app.txt_desc.insert("1.0", "Planet ohne Namen")
        self.app.set_edition(locate.PUBLIC)
        self.app.report_page.fill_auto()                            # wie beim Öffnen des Reiters
        self.assertEqual(self.shown(), ("aaaa1111", locate.BETA))
        self.app.new_case(keep=False)
        self.assertEqual(self.shown(), ("bbbb2222", locate.PUBLIC))

    def test_typed_in_beginner_mode_counts(self):
        self.app.set_mode("anfaenger")
        self.app.beginner.txt.insert("1.0", "Planet ohne Namen")
        self.app.set_edition(locate.PUBLIC)
        self.assertEqual(self.shown(), ("aaaa1111", locate.BETA))

    def test_stands_of_the_other_edition_are_ignored(self):
        app, old = self.app, {"x": "X"}
        app.stands.put("bilder", "bbbb2222", old, 100)               # öffentliche Version im Ordner der Beta: Rest aus 1.33.0
        self.assertEqual(app.stands.before("bilder", "aaaa1111", 300), {})
        app.stands.put("bilder", "aaaa0000", old, 50)
        self.assertEqual(app.stands.before("bilder", "aaaa1111", 300)["version"], "aaaa0000")
        with mock.patch.object(gui.pages.vs, "recent_versions", lambda mod, n=15: [("aaaa1111", ""), ("aaaa0001", "")] if "beta" in str(mod) else []):
            app._versions_of = (None,)
            self.assertTrue(app.foreign("aaaa0000"))                 # laut Git nie eine Version der Beta
            self.assertFalse(app.foreign("aaaa0001") or app.foreign("aaaa1111"))
            app.set_edition(locate.PUBLIC)
            self.assertTrue(app.foreign("aaaa0001") and app.foreign("aaaa1111"))
            self.assertFalse(app.foreign("bbbb2222") or app.foreign("bbbb1111"))

    def test_same_version_in_both_folders_is_not_foreign(self):
        for folder in self.mods.values():
            (Path(folder) / "interface" / "frontend.gui").write_text('name = "stnh_version" text = "cccc3333"', encoding="utf-8")
        self.app.check_mod_version()
        self.assertFalse(self.app.foreign("cccc3333"))

    def test_empty_list_says_why(self):
        app, page = self.app, self.app.audit_page
        shown = lambda hint: bool(hint.winfo_manager())
        issues = [gui.auditpage.audit.Issue(gui.auditpage.audit.PICTURE, gui.auditpage.audit.SURE, f"GFX_{n}", "a.gfx", 1, "") for n in range(3)]
        app.stands.put("bilder", "aaaa0000", {page._id(i): "" for i in issues}, 50)
        page._done(issues, "bilder")
        self.assertEqual((page.var_new.get(), page.visible(), shown(page.hint)), (True, [], True))
        self.assertIn("blendet 3 Einträge aus", page.hint.var_text.get())
        page.hint.button.invoke()
        self.assertEqual((len(page.visible()), shown(page.hint), page.var_new.get()), (3, False, False))
        page.var_search.set("gibt es nicht")                         # aus anderem Grund leer: kein Hinweis
        self.assertFalse(shown(page.hint))
        f = gui.scanner.Finding(**{x.name: "" for x in gui.dataclasses.fields(gui.scanner.Finding)} | {"status": "FEHLT_BEIDE", "key": "k", "file": "f", "line": 1})
        app.findings, app._scan_old = [f], {app._scan_id(f): ""}
        app.var_scan_new.set(True)
        app.apply_filter()
        self.assertTrue(shown(app._loc_hint))
        app.set_edition(locate.PUBLIC)                               # andere Mod: Liste leer, kein Hinweis
        self.assertFalse(shown(app._loc_hint) or shown(page.hint))

    def test_suggestion_gets_the_new_version(self):
        self.app.set_edition(locate.PUBLIC)
        win = gui.suggest.Window(self.app, self.app.SUGGESTIONS)
        self.assertEqual((win.s.mod_version, win.s.edition), ("bbbb2222", locate.PUBLIC))
        win.destroy()


if __name__ == "__main__":
    unittest.main()
