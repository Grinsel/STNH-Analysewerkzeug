"""Spieler, Beta-Tester oder Entwickler, und was vom Entwicklungsstand nie hinausgeht (role.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import guard  # noqa: E402
import gui  # noqa: E402
import role  # noqa: E402
import setupwin  # noqa: E402
import signin  # noqa: E402
import standfolder  # noqa: E402
import tellrepo  # noqa: E402
import whichmod  # noqa: E402
import trouble  # noqa: E402
from appcase import AppCase  # noqa: E402

URL = "https://someone:pass123@git.example.org/secret-team/hidden-mod-dev.git"


def repo(folder: Path, url: str = URL) -> Path:
    (folder / ".git").mkdir(parents=True)
    (folder / "common").mkdir()
    (folder / ".git" / "config").write_text(f'[core]\n\tbare = false\n[remote "origin"]\n\turl = {url}\n', encoding="utf-8")
    return folder


class AtTheTop(AppCase):
    def test_who_one_is_stands_at_the_top(self):
        app = self.app
        app.show_settings("general")
        win = app._settings
        for n, name in enumerate(role.ROLES.values()):
            win.cmb_role.current(n)
            win.cmb_role.event_generate("<<ComboboxSelected>>")
            app.update()
            self.assertTrue(app.header.line.endswith(f" · {name}"), app.header.line)
            self.assertNotIn(name, app.lbl_mod.cget("text"))      # mit Kopfzeile steht es nur dort
        win.close()
        app.set_language("en")
        self.assertTrue(app.header.line.endswith(" · Developer"), app.header.line)
        app.set_language("de")
        app.set_theme(form="classic")
        self.assertTrue(app.lbl_mod.cget("text").endswith(" · Entwickler"), app.lbl_mod.cget("text"))
        app.set_theme(form="round")
        self.assertNotIn("Entwickler", app.lbl_mod.cget("text"))

    def test_it_is_in_no_report(self):
        import forai
        app = self.app
        app.cfg["role"] = role.TESTER
        app.set_mode("experte")
        app.set_theme(form="classic")
        app.deiconify()
        app.update()
        self.assertIn("Beta-Tester", app.lbl_mod.cget("text"))
        app.report_page.vars["title"].set("Titel")
        app.report_page.preview()
        for text in (app.report_page.txt_prev.get("1.0", "end"), "\n".join(forai.plan(app))):
            self.assertNotIn("Beta-Tester", text)


class Words(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(role.keep, {})
        self.dir = Path(tmp.name)
        self.dev = repo(self.dir / "MeinDevOrdner")

    def test_name_and_address_are_recognised(self):
        for url in (URL, "git@git.example.org:secret-team/hidden-mod-dev.git", "ssh://git@git.example.org:2222/secret-team/hidden-mod-dev"):
            (self.dev / ".git" / "config").write_text(f"[remote \"o\"]\n url = {url}\n", encoding="utf-8")
            role.keep({"dev_root": str(self.dev)})
            for text in ("siehe secret-team/hidden-mod-dev", "Repo HIDDEN-MOD-DEV, Zweig x", "in MeinDevOrdner/common", str(self.dev / "common" / "a.txt")):
                self.assertTrue(role.told(text), (url, text))
            self.assertFalse(role.told("ein ganz normaler Bericht über hidden mods"))
            self.assertFalse(any("pass123" in w for w in role.known()))

    def test_a_common_name_does_not_block_every_report(self):
        role.keep({"dev_root": str(repo(self.dir / "stnh", "https://example.org/team/star-trek-new-horizons.git"))})
        self.assertFalse(role.told("Star-Trek-New-Horizons, STNH und Stellaris"))
        self.assertTrue(role.told("team/star-trek-new-horizons"))

    def test_a_second_working_folder_of_the_same_repo(self):
        two = self.dir / "zweiter"
        at = self.dev / ".git" / "worktrees" / "zweiter"
        at.mkdir(parents=True)
        two.mkdir()
        (at / "commondir").write_text("../..\n", encoding="utf-8")
        (two / ".git").write_text(f"gitdir: {at}\n", encoding="utf-8")
        role.keep({"dev_root": str(two)})
        self.assertTrue(role.told("hidden-mod-dev"))

    def test_a_strange_mod_never_leads_to_another_computer(self):
        two = self.dir / "fremd"
        two.mkdir()
        for to in ("//evil.example/share/x", "\\\\evil.example\\share\\x"):
            (two / ".git").write_text(f"gitdir: {to}\n", encoding="utf-8")
            with mock.patch.object(Path, "resolve", side_effect=AssertionError("nachgesehen")):
                self.assertIsNone(role.git_config(two))
        (self.dev / ".git" / "commondir").write_text("//evil.example/share\n", encoding="utf-8")
        self.assertIsNone(role.git_config(self.dev))

    def test_it_never_leaves_through_github(self):
        role.keep({"dev_root": str(self.dev)})
        a = signin.Account(mock.Mock(read=lambda: {"token": "t", "login": "x"}))
        with mock.patch.object(signin, "send", return_value=(201, {"number": 5})) as sent:
            for go in (lambda: a.report("Titel", "steht in hidden-mod-dev"), lambda: a.report("hidden-mod-dev", "x"), lambda: a.comment(3, "secret-team/hidden-mod-dev")):
                self.assertRaises(signin.Refused, go)
            self.assertFalse(sent.called)
            self.assertEqual(a.report("Titel", "alles gut"), 5)
        clean = trouble.scrub("Fehler in hidden-mod-dev", (), secrets=role.known())
        self.assertNotIn("hidden", clean)

    def test_folders_do_not_overlap_and_nothing_is_written_there(self):
        cfg = {"dev_root": str(self.dev), "release_root": str(self.dir / "raus"), "mod_root": str(self.dir / "mod")}
        self.assertTrue(role.misfit("mod_root", str(self.dev), cfg))
        self.assertTrue(role.misfit("mod_root", str(self.dev / "common"), cfg))
        self.assertTrue(role.misfit("dev_root", str(self.dir / "mod"), cfg))
        self.assertFalse(role.misfit("mod_root", str(self.dir / "raus"), cfg))
        self.assertFalse(role.misfit("dev_root", "", cfg))
        for key in role.KEYS:
            self.assertIn("Ordner der Entwickler", standfolder.forbidden(Path(cfg[key]) / "x", cfg))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(role.keep, {})
        self.dev = repo(Path(self.app.CASES).parent / "MeinDevOrdner")

    def settings(self):
        self.app.deiconify()
        self.app.show_settings("folders")
        self.app.update()
        return self.app._settings

    def test_a_development_state_stays_secret(self):
        app = self.app
        app.set_mods({str(self.dev): role.DEV})
        saved = json.loads(gui.CONFIG_FILE.read_text(encoding="utf-8"))
        self.assertEqual(saved["dev_root"], str(self.dev))
        self.assertTrue(guard.near(self.dev / "common") and role.told("hidden-mod-dev"))
        app.copy_str("steht in hidden-mod-dev")
        self.assertIn("nicht öffentlich", app.var_info.get())

    def test_every_development_state_and_every_unknown_folder_counts(self):
        """Nicht nur der erste, siehe G292."""
        app = self.app
        two, open_ = repo(self.dev.parent / "ZweiterStand", "https://git.example.org/team/second-hidden-repo.git"), repo(self.dev.parent / "WerWeissEs", "https://git.example.org/team/third-hidden-repo.git")
        app.set_mods({str(self.dev): role.DEV, str(two): role.DEV, str(open_): ""})
        for text in ("hidden-mod-dev", "second-hidden-repo", "third-hidden-repo", "ZweiterStand", "WerWeissEs"):
            self.assertTrue(role.told(f"siehe {text}, danke"), text)
        for path in (self.dev, two, open_, two / "common"):
            self.assertTrue(whichmod.set_apart(path), path)
            self.assertTrue(role.misfit("mod_root", str(path), app.cfg), path)
            self.assertFalse(app.set_folder("mod_root", str(path)))
        self.assertFalse({str(self.dev), str(two), str(open_)} & set(app.editions().values()))
        app.set_mods({str(open_): "public"})
        self.assertFalse(role.told("third-hidden-repo"))

    def test_the_form_in_the_browser_is_barred_too(self):
        role.keep({"dev_root": str(self.dev)})
        said = mock.Mock()
        win = mock.Mock(app=self.app, head="Something", r=None, lbl=said)
        with mock.patch.object(tellrepo, "by_hand", lambda r: "seen in hidden-mod-dev"), mock.patch.object(tellrepo.webbrowser, "open") as opened, mock.patch.object(self.app, "copy_str") as copied:
            tellrepo.Window.form(win)
            self.assertFalse(opened.called or copied.called)
            said.configure.assert_called_once_with(text=role.SECRET)
            role.keep({})
            tellrepo.Window.form(win)
            self.assertTrue(opened.called and copied.called)

    def test_the_development_state_is_never_the_mod(self):
        app = self.app
        before = app.cfg["mod_root"]
        self.assertTrue(app.set_folder("dev_root", str(self.dev)))
        self.assertFalse(app.set_folder("mod_root", str(self.dev)))
        self.assertEqual((app.cfg["mod_root"], app.var_mod.get()), (before, before))
        self.assertFalse(app.set_folder("dev_root", before))

    def test_first_start_asks_who_you_are(self):
        app, got = self.app, []
        card = setupwin.Cards(app, got.append)
        self.addCleanup(card.destroy)
        for b in card.winfo_children():
            for r in b.winfo_children():
                if r.winfo_class() == "TRadiobutton" and str(r.cget("value")) == role.DEV:
                    r.invoke()
        self.assertEqual((app.cfg["role"], card.lbl_role.cget("text"), got), (role.DEV, role.WHAT[role.DEV], []))


if __name__ == "__main__":
    unittest.main()
