"""Welcher Ordner von STNH ist was? (whichmod.py, foldersfound.py) Start: python -m unittest discover tests"""
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import foldersfound  # noqa: E402
import gui  # noqa: E402
import locate  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
import whichmod as wm  # noqa: E402
from appcase import AppCase  # noqa: E402
from test_sides import commit, git  # noqa: E402

BETAS = ("7e555e79", "c0ffee12", "0badcafe")
WORK = ("Fix trade routes", "facade of the starbase", "Merge branch main", "decade counter")


def stnh(path: Path, version: str = "", texts: tuple = (), more: str = "") -> Path:
    """Erfundener Ordner von STNH. texts: Commit-Texte, die ältesten zuerst."""
    for sub in ("common", "events", "localisation", "interface"):
        (path / sub).mkdir(parents=True, exist_ok=True)
    for i in range(22):
        (path / "events" / f"STH_{i}.txt").touch()
    if version:
        (path / "interface" / "frontend.gui").write_text(f'name = "stnh_version" text = "{version}"', encoding="utf-8")
    if more:
        (path / "descriptor.mod").write_text(more, encoding="utf-8")
    for n, text in enumerate(texts):
        if not n:
            git(path, "init", "-q", "-b", "main")
        (path / "common" / "n.txt").write_text(str(n), encoding="utf-8")
        commit(path, text)
    return path


class Clean:
    """whichmod und locate merken sich Einstellungen im Modul."""

    def clean(self):
        kept = set(wm.released), set(wm.tested)

        def back():
            locate.choose({})
            wm.apart.clear()
            wm.released.clear()
            wm.tested.clear()
            wm.released.update(kept[0])
            wm.tested.update(kept[1])
        self.addCleanup(back)
        wm.apart.clear()
        locate.choose({})


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class Which(Clean, unittest.TestCase):
    def setUp(self):
        self.clean()
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name).resolve()
        self.docs, self.mods = self.d / "docs", self.d / "docs" / "mod"
        self.mods.mkdir(parents=True)
        self.shop = self.d / "steam" / locate.WORKSHOP
        p = mock.patch.object(locate, "steam_libraries", lambda: [self.d / "steam"])
        p.start()
        self.addCleanup(p.stop)

    def look(self):
        return {f.root.name: (f.kind, f.sure) for f in wm.look([self.docs], fresh=True)}

    def test_only_the_workshop(self):
        stnh(self.shop, "287b59")
        rows = wm.look([self.docs])
        self.assertEqual([(f.kind, f.sure, f.version) for f in rows], [(wm.PUBLIC, True, "287b59")])
        self.assertFalse(wm.unclear(rows))
        self.assertEqual(locate.mod([self.docs]), self.shop)

    def test_workshop_and_beta(self):
        """So liegt es bei Spock: keine Frage."""
        stnh(self.shop, "287b59")
        beta = stnh(self.mods / "newhorizons", BETAS[-1], BETAS)
        self.assertEqual(self.look(), {"688086068": (wm.PUBLIC, True), "newhorizons": (wm.BETA, True)})
        self.assertFalse(wm.unclear(wm.look([self.docs])))
        self.assertEqual(locate.editions([self.docs]), {"beta": beta, "public": self.shop})
        self.assertEqual(locate.mod([self.docs]), beta)

    def test_a_beta_with_one_commit(self):
        stnh(self.mods / "a", "7e555e79", ("7e555e79",))
        stnh(self.mods / "b", "11111111", ("7e555e79",))     # der Text passt nicht zur Version im Ordner
        self.assertEqual(self.look(), {"a": (wm.BETA, True), "b": (wm.DEV, False)})

    def test_published_in_the_mod_folder_and_development(self):
        """So liegt es vermutlich bei Grinsel."""
        public, dev = stnh(self.mods / "stnh", "287b59"), stnh(self.mods / "newhorizons", "12345678", WORK)
        self.assertEqual(self.look(), {"stnh": (wm.PUBLIC, True), "newhorizons": (wm.DEV, False)})
        self.assertTrue(wm.unclear(wm.look([self.docs])))
        self.assertEqual((locate.editions([self.docs]), locate.mod([self.docs])), ({"public": public}, public))
        with mock.patch.object(locate, "documents", lambda: [self.docs]):
            got = locate.settings({"mod_root": "", "game_root": str(self.d)})
        self.assertEqual((got["mod_root"], got["edition_of"]), (str(public), {locate.key(public): locate.PUBLIC}))
        self.assertNotIn(str(dev), json.dumps(got))

    def test_development_alone_is_never_taken(self):
        for texts in (WORK, (*WORK, *BETAS), (*BETAS, "Fix it"), ("facade", "decade", "accede")):
            with self.subTest(texts):
                shutil.rmtree(self.mods, ignore_errors=True)
                dev = stnh(self.mods / f"d{len(texts)}{texts[0][:3]}", "12345678", texts)
                self.assertEqual([(f.kind, f.sure) for f in wm.look([self.docs], fresh=True)], [(wm.DEV, False)])
                self.assertEqual((locate.editions([self.docs]), locate.mod([self.docs])), ({}, None))
                self.assertTrue(dev.is_dir())

    def test_all_four(self):
        stnh(self.shop, "287b59")
        beta = stnh(self.mods / "sehr_langer_name_der_beta", BETAS[-1], BETAS)
        stnh(self.mods / "dev", "12345678", WORK)
        stnh(self.mods / "out", "99999999", more='remote_file_id="688086068"')
        self.assertEqual(self.look(), {"688086068": (wm.PUBLIC, True), beta.name: (wm.BETA, True), "dev": (wm.DEV, False), "out": (wm.RELEASE, False)})
        self.assertEqual(locate.mod([self.docs]), beta)      # der kürzere Pfad des Entwicklungsstands zählt nicht

    def test_two_copies_of_the_beta(self):
        a, b = stnh(self.mods / "a", BETAS[-1], BETAS), stnh(self.mods / "bb", BETAS[-1], BETAS)
        rows = wm.look([self.docs])
        self.assertEqual({f.root for f in rows}, {a, b})     # keine fällt weg
        self.assertTrue(wm.unclear(rows))
        self.assertIsNone(locate.mod([self.docs]))
        stnh(self.shop, "287b59")
        self.assertEqual(locate.mod([self.docs]), self.shop)

    def test_known_versions_and_the_unknown(self):
        stnh(self.mods / "a", "aaaa1111")
        self.assertEqual(self.look(), {"a": (wm.UNKNOWN, False)})
        wm.know([], ["aaaa1111"])
        self.assertEqual(self.look(), {"a": (wm.BETA, True)})
        stnh(self.mods / "leer")
        self.assertEqual(self.look()["leer"], (wm.UNKNOWN, False))

    def test_entered_folders_are_never_a_beta(self):
        """Auch ein Verlauf wie bei der Beta ändert daran nichts, ebenso wenig ein Ordner darin."""
        d = stnh(self.mods / "a", BETAS[-1], BETAS)
        for key, kind in (("dev_root", wm.DEV), ("release_root", wm.RELEASE)):
            wm.keep({key: str(d)})
            self.assertEqual(self.look(), {"a": (kind, True)})
            self.assertEqual((locate.editions([self.docs]), locate.mod([self.docs]), wm.set_apart(d / "sub"), wm.set_apart(str(d) + "2")), ({}, None, kind, ""))

    def test_a_link_to_another_computer_is_not_followed(self):
        d = stnh(self.mods / "a", "12345678")
        (d / ".git").write_text("gitdir: //fremd/x/.git", encoding="utf-8")
        with mock.patch.object(role.Path, "resolve", lambda s, strict=False: self.fail(f"nachgesehen: {s}") if "fremd" in str(s) else s):
            self.assertEqual(self.look(), {"a": (wm.UNKNOWN, False)})
        (self.mods / "weit.mod").write_text('path="//fremd/x/mod"', encoding="utf-8")
        with mock.patch.object(locate, "is_mod", lambda p: self.fail(str(p)) if "fremd" in str(p) else (p / "common").is_dir()):
            locate.candidates([self.docs])
        self.assertTrue(wm.far("//fremd/x"))
        self.assertFalse(wm.far(self.d))

    def test_no_address_anywhere(self):
        d = stnh(self.mods / "dev", "12345678", WORK)
        git(d, "remote", "add", "origin", "https://user:geheim@git.example.org/team/geheimes-repo.git")
        self.assertNotRegex(repr(wm.look([self.docs], fresh=True)), "example|geheim")


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class InTheTool(Clean, AppCase):
    def setUp(self):
        self.clean()
        super().setUp()
        self.d = Path(self.app.cfg["game_root"]).parent.resolve() / "neu"
        self.public = stnh(self.d / "stnh", "287b59")
        self.dev = stnh(self.d / "newhorizons", "12345678", WORK)
        self.beta = stnh(self.d / "beta_a", BETAS[-1], BETAS)
        self.roots = [self.public, self.dev, self.beta]
        p = mock.patch.object(locate, "candidates", lambda docs: list(self.roots))
        p.start()
        self.addCleanup(p.stop)

    def open(self):
        for w in (getattr(self.app, "_folders_found", None),):
            if w and w.winfo_exists():
                w.destroy()
        return foldersfound.show(self.app, wm.look([], fresh=True))

    def mark(self, win, root, kind):
        win.tree.selection_set(str(next(n for n, f in enumerate(win.rows) if f.root == root)))
        self.app.update()
        win.cmb.current(list(foldersfound.CHOICES).index(kind))
        win.cmb.event_generate("<<ComboboxSelected>>")
        self.app.update()

    def test_the_first_start_takes_no_development(self):
        """Der ganze erste Start, auch wenn der Entwicklungsstand im üblichen Ordner liegt."""
        docs = self.d / "docs"
        dev = stnh(docs / "mod" / "newhorizons", "12345678", WORK)
        self.roots = [dev]
        with mock.patch.object(gui, "CONFIG_FILE", self.d / "gibt_es_nicht.json"), mock.patch.dict(gui.DEFAULTS, mod_root=str(dev)), \
                mock.patch.object(gui.locate, "settings", REAL_SETTINGS), mock.patch.object(gui.locate, "editions", REAL_EDITIONS), mock.patch.object(gui.locate, "documents", lambda: [docs]):
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], cfg["ask_edition"]), ("", False))
            self.assertNotIn("12345678", json.dumps(cfg))
            self.roots = [dev, self.public]
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], locate.edition(cfg["mod_root"]), cfg["ask_edition"]), (str(self.public), locate.PUBLIC, False))
            self.roots = [dev, self.public, self.beta]
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], locate.edition(cfg["mod_root"]), cfg["ask_edition"]), (str(self.beta), locate.BETA, True))

    def test_the_window_shows_all_and_asks(self):
        app = self.app
        win = self.open()
        app.update()
        self.assertEqual({win.tree.set(i, "root"): win.tree.set(i, "kind") for i in win.tree.get_children()},
                         {str(self.public): "Veröffentlichte Fassung", str(self.dev): "Entwicklungsstand", str(self.beta): "Beta"})
        self.assertEqual({win.tree.set(i, "version") for i in win.tree.get_children()}, {"287b59", "12345678", BETAS[-1]})
        win.save()
        self.assertFalse(win.winfo_exists())
        cfg = app.cfg
        self.assertEqual((cfg["dev_root"], cfg["mod_beta"], cfg["mod_public"]), tuple(map(str, (self.dev, self.beta, self.public))))
        self.assertEqual(cfg["mod_root"], self.mods[locate.BETA])      # der eingestellte Ordner bleibt
        self.assertEqual({k for k, p in app.editions().items() if p == str(self.dev)}, set())
        self.assertNotIn(str(self.dev), [str(s.root) for s in sides.found(app.editions(), cfg) if s.key == sides.BETA])
        self.assertEqual(locate.edition(self.public), locate.PUBLIC)

    def test_nothing_set_yet(self):
        app = self.app
        app.cfg.update(mod_root="", mod_beta="", mod_public="")
        app.var_mod.set("")
        self.roots = [self.dev]
        win = self.open()
        win.save()
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"], app.cfg["dev_root"]), ("", "", str(self.dev)))
        self.roots = [self.dev, self.public]
        self.open().save()
        self.assertEqual((app.cfg["mod_root"], app.edition), (str(self.public), locate.PUBLIC))

    def test_a_folder_used_as_beta_turns_out_to_be_the_development(self):
        app = self.app
        app.set_folder("mod_root", str(self.dev))            # so stand es bei jemandem schon in den Einstellungen
        self.assertEqual(app.cfg["mod_beta"], str(self.dev))
        self.open().save()
        self.assertEqual((app.cfg["mod_root"], app.cfg["dev_root"], app.edition), (str(self.beta), str(self.dev), locate.BETA))

    def test_two_of_a_kind(self):
        app = self.app
        app.cfg.update(mod_root="", mod_beta="", mod_public="")
        other = stnh(self.d / "beta_bb", BETAS[-1], BETAS)
        self.roots = [self.beta, other]
        win = self.open()
        app.update()
        self.assertEqual(set(win.want.values()), {wm.UNKNOWN})      # beides ist die Beta, welche gilt, sagt der Mensch
        self.assertIn("Beta", win.tree.set("0", "kind"))
        for f in (self.beta, other):
            self.mark(win, f, wm.BETA)
        win.save()
        self.assertTrue(win.winfo_exists())
        self.assertIn("Zwei Ordner", str(win.lbl.cget("text")))
        self.mark(win, self.beta, foldersfound.SKIP)
        win.save()
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"]), (str(other), str(other)))

    def test_do_not_use_counts_for_the_one_in_use(self):
        """Zwei Kopien der Beta, die gerade benutzte auf „Nicht benutzen“: Danach gilt die andere überall."""
        app = self.app
        other = stnh(self.d / "beta_bb", BETAS[-1], BETAS)
        app.cfg.update(mod_root=str(self.beta), mod_beta=str(self.beta), mod_public="")
        app.var_mod.set(str(self.beta))
        self.roots = [self.beta, other]
        win = self.open()
        app.update()
        self.mark(win, self.beta, foldersfound.SKIP)
        self.mark(win, other, wm.BETA)
        win.save()
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"], app.var_mod.get()), (str(other),) * 3)

    def test_the_last_folder_is_not_taken_away(self):
        app = self.app
        app.cfg.update(mod_root=str(self.beta), mod_beta=str(self.beta), mod_public="")
        self.roots = [self.beta]
        win = self.open()
        app.update()
        self.mark(win, self.beta, foldersfound.SKIP)
        win.save()
        self.assertTrue(win.winfo_exists())
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"]), (str(self.beta), str(self.beta)))
        self.assertIn("kein Ordner der Mod", app.var_info.get())

    def test_an_unused_public_one_is_forgotten(self):
        app = self.app
        app.cfg.update(mod_root=str(self.beta), mod_beta=str(self.beta), mod_public=str(self.public))
        self.roots = [self.beta, self.public]
        win = self.open()
        app.update()
        self.mark(win, self.public, foldersfound.SKIP)
        win.save()
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"], app.cfg["mod_public"]), (str(self.beta), str(self.beta), ""))

    def test_only_asked_when_something_is_open(self):
        app, shown = self.app, []
        with mock.patch.object(foldersfound, "show", lambda *a: shown.append(a)):
            for rows, want in (([self.public, self.beta], 0), ([self.public], 0), ([], 0), ([self.public, self.dev], 1)):
                self.roots, before = rows, len(shown)
                foldersfound.at_start(app, lambda docs: wm.look(docs, fresh=True))
                end = time.time() + 3
                while time.time() < end and len(shown) == before:
                    app.update()
                    time.sleep(.02)
                    if not want and time.time() > end - 2:
                        break
                self.assertEqual(len(shown) - before, want, rows)

    def test_look_again(self):
        win = self.open()
        self.roots = [self.public]
        win.btn_look.invoke()
        end = time.time() + 8
        while time.time() < end and len(win.rows) != 1:
            self.app.update()
            time.sleep(.02)
        self.assertEqual([f.root for f in win.rows if f.root in (self.public, self.dev)], [self.public])


REAL_SETTINGS, REAL_EDITIONS = locate.settings, locate.editions

if __name__ == "__main__":
    unittest.main()
