"""Umschalten zwischen Beta und öffentlicher Fassung: Version und Fassung müssen zusammenpassen. Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import locate  # noqa: E402
import tellrepo  # noqa: E402
import testmod  # noqa: E402
from appcase import AppCase  # noqa: E402


class SwitchEdition(AppCase):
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

    def test_a_folder_outside_the_workshop_is_the_public_edition(self):
        """Grinsel hat dort die Fassung liegen, die in den Workshop geht. Im Bericht stand „beta“."""
        app, r = self.app, self.app.report_page
        app.txt_desc.insert("1.0", "Planet ohne Namen")
        r.vars["title"].set("Planet without a name")
        r._set(r.txt["problem"], "1. Look")
        app.save_case()
        draft = app.case_id()
        app.new_case(keep=False)
        self.assertEqual(self.shown(), ("aaaa1111", locate.BETA))
        self.assertTrue(app.declare(locate.PUBLIC))
        self.assertEqual(self.shown(), ("aaaa1111", locate.PUBLIC))
        self.assertEqual((app.cfg["mod_public"], app.cfg["mod_beta"]), (self.mods[locate.BETA], ""))
        self.assertEqual(json.loads((app.CASES / f"{draft}.json").read_text(encoding="utf-8"))["bugreport"]["edition"], locate.PUBLIC)      # der Entwurf dazu geht mit
        app._load_case(app.CASES / f"{draft}.json")
        self.assertTrue(r.public)
        self.assertIn("aaaa1111 (release)", tellrepo.body(r.build(), []))
        self.assertEqual(testmod.TestMod(self.mods[locate.BETA]).mods_dir, Path(self.mods[locate.BETA]).parent)      # neben dem Ordner, nicht dort, wo Steam aufräumt
        self.assertTrue(app.declare(locate.BETA))                    # und zurück
        self.assertEqual(app.edition, locate.BETA)
        app._busy = True
        self.assertFalse(app.declare(locate.PUBLIC))
        app._busy = False
        self.assertEqual(app.edition, locate.BETA)

    def test_a_reported_case_keeps_what_went_out(self):
        app = self.app
        app.txt_desc.insert("1.0", "Planet ohne Namen")
        app.report_page.set_status("gemeldet")
        case = app.case_id()
        app.new_case(keep=False)
        app.declare(locate.PUBLIC)
        self.assertEqual(json.loads((app.CASES / f"{case}.json").read_text(encoding="utf-8"))["bugreport"]["edition"], locate.BETA)

    def test_asked_once_when_the_version_is_published(self):
        app, asked = self.app, []
        app.ask_what_it_is()
        self.assertEqual(app.edition, locate.BETA)                    # unbekannte Version: keine Frage
        app.repo.published = ["aaaa1111"]
        for answer, want in ((False, locate.BETA), (True, locate.PUBLIC)):
            app.cfg["edition_of"], app._asked_what = {}, ()
            locate.choose({})
            with mock.patch.object(gui.messagebox, "askyesno", lambda *a, answer=answer, **k: asked.append(a[1]) or answer):
                app.ask_what_it_is()
                app.ask_what_it_is()
            self.assertEqual(app.edition, want)
        self.assertEqual(len(asked), 2)
        self.assertIn("aaaa1111", asked[0])

    def test_chosen_in_the_settings(self):
        app = self.app
        app.show_settings()
        win = app._settings
        p, k = win.mods, locate.key(app.cfg["mod_root"])
        self.assertEqual(p.tree.set(k, "kind"), "Beta")
        p.tree.selection_set(k)
        app.update()
        p.set_kind(locate.PUBLIC)
        self.assertEqual((app.edition, p.tree.set(k, "kind"), p.tree.set(k, "used")), (locate.PUBLIC, "Veröffentlicht", "✓"))
        win.close()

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
