"""Welcher Ordner von STNH ist was? (whichmod.py, modlist.py, modpanel.py) Start: python -m unittest discover tests"""
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import locate  # noqa: E402
import modlist  # noqa: E402
import modpanel  # noqa: E402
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

    def start(self, *want):
        """Wie nach dem ersten Start: Sicheres kommt in die Liste."""
        shown = []
        with mock.patch.object(self.app, "show_settings", shown.append):
            modpanel.at_start(self.app, lambda docs: wm.look(docs, fresh=True))
            end = time.time() + 8
            while time.time() < end and not all(modlist.find(self.app.cfg.get("mods") or [], p) for p in want):
                self.app.update()
                time.sleep(.02)
            self.app.update()
        return shown

    def kinds(self):
        return {Path(x["path"]).name: x["kind"] for x in modlist.rows(self.app.cfg)}

    def test_the_first_start_takes_no_development(self):
        """Der ganze erste Start, auch wenn der Entwicklungsstand im üblichen Ordner liegt."""
        docs = self.d / "docs"
        dev = stnh(docs / "mod" / "newhorizons", "12345678", WORK)
        self.roots = [dev]
        with mock.patch.object(gui, "CONFIG_FILE", self.d / "gibt_es_nicht.json"), mock.patch.dict(gui.DEFAULTS, mod_root=str(dev)), \
                mock.patch.object(gui.locate, "settings", REAL_SETTINGS), mock.patch.object(gui.locate, "editions", REAL_EDITIONS), mock.patch.object(gui.locate, "documents", lambda: [docs]):
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], cfg["ask_edition"], cfg["mods"]), ("", False, []))
            self.assertNotIn("12345678", json.dumps(cfg))
            self.roots = [dev, self.public]
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], locate.edition(cfg["mod_root"]), cfg["ask_edition"]), (str(self.public), locate.PUBLIC, False))
            self.roots = [dev, self.public, self.beta]
            cfg = gui.load_config()
            self.assertEqual((cfg["mod_root"], locate.edition(cfg["mod_root"]), cfg["ask_edition"]), (str(self.beta), locate.BETA, True))

    def test_what_is_certain_comes_by_itself_and_the_rest_is_asked(self):
        app = self.app
        self.assertEqual(self.start(self.public, self.dev, self.beta), ["folders"])
        got = self.kinds()
        self.assertEqual((got["stnh"], got["newhorizons"], got["beta_a"]), (wm.PUBLIC, wm.UNKNOWN, wm.BETA))
        self.assertEqual(app.cfg["mod_root"], self.mods[locate.BETA])                         # der eingestellte Ordner bleibt
        self.assertNotIn(str(self.dev), app.editions().values())
        self.assertFalse(app.set_folder("mod_root", str(self.dev)))                           # ohne Angabe gilt er als nicht öffentlich
        self.assertTrue(app.set_mods({str(self.dev): wm.DEV}))
        self.assertEqual(app.cfg["dev_root"], str(self.dev))
        self.assertNotIn(str(self.dev), [str(s.root) for s in sides.found(app.cfg) if s.key == sides.BETA])

    def test_nothing_set_yet(self):
        app = self.app
        app.cfg.update(mod_root="", mod_beta="", mod_public="", mods=[])
        app.var_mod.set("")
        self.assertTrue(app.set_mods({str(self.dev): wm.DEV}))
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"], app.cfg["dev_root"]), ("", "", str(self.dev)))
        self.assertTrue(app.set_mods({str(self.public): wm.PUBLIC}))
        self.assertEqual((app.cfg["mod_root"], app.edition), (str(self.public), locate.PUBLIC))

    def test_a_folder_used_as_beta_turns_out_to_be_the_development(self):
        app = self.app
        app.set_folder("mod_root", str(self.dev))            # so stand es bei jemandem schon in den Einstellungen
        self.assertEqual(app.cfg["mod_beta"], str(self.dev))
        app.set_mods({str(self.beta): wm.BETA})
        app.set_mods({str(self.dev): wm.DEV})
        self.assertNotEqual(app.cfg["mod_root"], str(self.dev))
        self.assertEqual((app.cfg["dev_root"], app.edition), (str(self.dev), locate.BETA))
        app.cfg.update(mods=[{"path": str(self.dev), "name": "x", "kind": wm.BETA}], mod_root=str(self.dev), mod_beta=str(self.dev), mod_public="", dev_root="")
        self.assertTrue(app.set_mods({str(self.dev): wm.DEV}))                                # auch wenn dann gar kein Ordner mehr da ist
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"]), ("", ""))

    def test_many_of_a_kind(self):
        app = self.app
        other = stnh(self.d / "beta_bb", BETAS[-1], BETAS)
        app.set_mods({str(self.beta): wm.BETA, str(other): wm.BETA})
        self.assertEqual([k for k in self.kinds().values() if k == wm.BETA], [wm.BETA] * 3)
        self.assertEqual(app.cfg["mod_beta"], app.cfg["mod_root"])
        self.assertTrue(app.set_folder("mod_root", str(other)))
        self.assertEqual((app.cfg["mod_beta"], app.edition), (str(other), locate.BETA))
        self.assertTrue(app.set_mods({str(other): modlist.SKIP}))
        self.assertNotEqual(app.cfg["mod_root"], str(other))                                  # „Nicht benutzen“ gilt auch für den benutzten

    def test_the_last_folder_is_not_taken_away(self):
        app = self.app
        app.cfg.update(mod_root=str(self.beta), mod_beta=str(self.beta), mod_public="", mods=[{"path": str(self.beta), "name": "x", "kind": wm.BETA}], edition_of={})
        self.assertFalse(app.set_mods({str(self.beta): modlist.SKIP}))
        self.assertEqual((app.cfg["mod_root"], app.cfg["mod_beta"]), (str(self.beta), str(self.beta)))
        self.assertIn("kein Ordner der Mod", app.var_info.get())

    def test_taken_out_stays_out_and_the_folder_stays(self):
        app = self.app
        self.start(self.public)
        app.set_mods({}, out=[str(self.public)])
        self.assertNotIn("stnh", self.kinds())
        self.assertEqual((app.cfg["mod_public"] == str(self.public), (self.public / "common").is_dir()), (False, True))
        self.assertEqual(modpanel.new_ones(app.cfg, wm.look([], fresh=True)).get(str(self.public)), None)
        app.set_mods({str(self.public): wm.PUBLIC})
        self.assertIn("stnh", self.kinds())

    # ---------- Einstellungen ----------
    def panel(self, want=()):
        self.app.deiconify()
        self.app.show_settings("folders")
        p = self.app._settings.mods
        end = time.time() + 8
        while time.time() < end and not all(p.tree.exists(locate.key(x)) and p.tree.set(locate.key(x), "version") != "–" for x in want):
            self.app.update()
            time.sleep(.02)
        return p

    def test_the_list_in_the_settings(self):
        app, p = self.app, self.panel((self.public, self.beta, self.dev))
        self.assertEqual({p.tree.set(locate.key(x), "kind") for x in (self.public, self.beta, self.dev)}, {"Veröffentlicht", "Beta", "❓ Bitte wählen"})
        self.assertEqual(p.tree.set(locate.key(self.beta), "version"), BETAS[-1])
        p.tree.selection_set(locate.key(self.dev))
        app.update()
        self.assertIn("Vorschlag: Entwicklungsstand", p.lbl.cget("text"))
        self.assertEqual(str(p.btn_use.cget("state")), "disabled")
        p.set_kind(wm.BETA)
        p.tree.selection_set(locate.key(self.dev))
        app.update()
        self.assertIn("sieht nach dem Entwicklungsstand aus", p.lbl.cget("text"))              # falsch eingetragen: ein Hinweis, keine Sperre
        p.tree.selection_set(locate.key(self.dev), locate.key(self.beta))
        app.update()
        p.set_kind(wm.DEV)                                                                    # mehrere zugleich
        self.assertEqual((self.kinds()["newhorizons"], self.kinds()["beta_a"]), (wm.DEV, wm.DEV))
        p.tree.selection_set(locate.key(self.public))
        app.update()
        with mock.patch.object(modpanel.simpledialog, "askstring", return_value="Die Alte"):
            p.name_it()
        self.assertEqual(p.tree.set(locate.key(self.public), "name"), "Die Alte")
        p.use()
        self.assertEqual((app.cfg["mod_root"], p.tree.set(locate.key(self.public), "used")), (str(self.public), "✓"))
        p.take_out()
        self.assertIn("deine Berichte", p.lbl.cget("text"))
        self.assertTrue(p.tree.exists(locate.key(self.public)))
        p.var.set("gibt es nicht")
        self.assertEqual(p.tree.get_children(), ())
        app._settings.close()

    def test_search_a_folder_with_many_copies(self):
        app, p = self.app, self.panel((self.public,))
        many = self.d / "viele"
        for n in range(4):
            stnh(many / f"tief{n % 2}" / f"kopie_{n}", "287b59" if n == 1 else "")
        with mock.patch.object(modpanel.filedialog, "askdirectory", return_value=str(many)):
            p.search()
        w, = [x for x in p.winfo_children() if isinstance(x, modpanel.Search)]
        end = time.time() + 8
        while time.time() < end and "Fertig" not in w.lbl.cget("text"):
            app.update()
            time.sleep(.02)
        self.assertEqual(len(w.marked()), 4)
        w.toggle(("0",))
        w.save()
        while time.time() < end and w.winfo_exists():
            app.update()
            time.sleep(.02)
        got = {k: v for k, v in self.kinds().items() if k.startswith("kopie_")}
        self.assertEqual((len(got), sorted(set(got.values()))), (3, ["", wm.PUBLIC] if "kopie_1" in got else [""]))
        app._settings.close()
    def beginner(self, *roots, active=()):
        """Erster Start als Anfänger."""
        app = self.app
        self.roots = list(roots)
        app.cfg.update(mods=[], mods_out=[], edition_of={}, mod_root="", mod_beta="", mod_public="", dev_root="", release_root="")
        app.var_mod.set("")
        app.set_mode("anfaenger")
        seen = []
        with mock.patch.object(app, "show_settings", seen.append), mock.patch.object(locate, "active", lambda docs: list(active)), mock.patch.object(app.beginner, "go", side_effect=app.beginner.go) as went:
            modpanel.at_start(app, lambda docs: wm.look(docs, fresh=True))
            end = time.time() + 8
            while time.time() < end and not went.called:
                app.update()
                time.sleep(.02)
            app.update()
        self.assertEqual(seen, [])                                              # nie die Einstellungen, nie ein Ordner
        self.assertNotIn("Ordner wählen …", [w.cget("text") for w in self.every(app.beginner) if w.winfo_class() == "TButton"])
        return app.beginner

    def every(self, w):
        for k in w.winfo_children():
            yield k
            yield from self.every(k)

    def test_beginner_with_the_workshop_only(self):
        b = self.beginner(self.public)
        self.assertEqual((Path(self.app.cfg["mod_root"]), b.unclear, self.app.edition), (self.public, [], locate.PUBLIC))

    def test_beginner_with_workshop_and_beta(self):
        self.beginner(self.public, self.beta)
        self.assertEqual(Path(self.app.cfg["mod_root"]), self.beta)
        self.beginner(self.public, self.beta, active=[self.public])             # es gilt, was im Launcher eingeschaltet ist
        self.assertEqual(Path(self.app.cfg["mod_root"]), self.public)

    def test_beginner_with_an_unclear_copy(self):
        odd = stnh(self.d / "kopie", "99999999")
        b = self.beginner(self.public, odd)
        self.assertEqual((Path(self.app.cfg["mod_root"]), b.unclear), (self.public, []))      # still beiseite
        b = self.beginner(odd)
        self.assertEqual(b.unclear, [str(odd)])
        self.assertTrue(b.row_which.winfo_manager())
        self.assertFalse(b._setup_rows[0][1].winfo_manager())
        next(w for w in b.row_which.winfo_children() if w.winfo_class() == "TButton" and w.cget("text") == "Beta vom Team").invoke()
        self.assertEqual((Path(self.app.cfg["mod_root"]), self.app.edition), (odd, locate.BETA))
        self.assertFalse(b.row_which.winfo_manager())

    def test_beginner_without_the_mod(self):
        for roots in ((), (self.dev,)):                                          # der Entwicklungsstand wird nicht einmal angeboten
            b = self.beginner(*roots)
            self.assertEqual((self.app.cfg["mod_root"], b.unclear), ("", []))
            self.assertTrue(b._setup_rows[0][1].winfo_manager())
            self.assertIn("Steam-Workshop", b._setup_rows[0][1].winfo_children()[0].cget("text"))

    def test_the_folder_list_grows_with_the_window(self):
        far = stnh(self.d / ("sehr_langer_name_" * 4) / "kopie", "99999999")
        self.start()
        self.app.set_mods({str(far): wm.BETA})
        self.app.deiconify()
        self.app.show_settings("folders")
        w = self.app._settings
        for _ in range(10):
            self.app.update()
        cell = w.mods.tree.set(locate.key(far), "root")
        self.assertTrue(cell.startswith("…") and cell.endswith("kopie"))
        before, high = w.mods.tree.winfo_height(), w.winfo_height()
        w.geometry(f"{w.winfo_width() + 150}x{high + 160}")
        end = time.time() + 5
        while time.time() < end and not (w.winfo_height() > high and w.mods.tree.winfo_height() - before >= w.winfo_height() - high - 4):
            self.app.update()
            time.sleep(.01)
        gained = w.winfo_height() - high                                         # auf einem niedrigen Bildschirm weniger als gewünscht
        self.assertGreater(gained, 10)
        self.assertGreaterEqual(w.mods.tree.winfo_height() - before, gained - 4)
        w.close()


class NoFolder(Clean, unittest.TestCase):
    """Fehlt ein Ordner, bleibt das Feld leer. Ein Punkt hieße: der eigene Ordner des Werkzeugs."""

    def test_an_empty_field_never_becomes_a_dot(self):
        field = lambda v: SimpleNamespace(get=lambda: v)
        app = SimpleNamespace(cfg={}, var_mod=field(""), var_game=field(" "))
        with mock.patch.object(gui, "save_config"):
            mod, game = gui.App._paths(app)
            self.assertEqual(app.cfg, {"mod_root": "", "game_root": ""})
            self.assertFalse(mod.is_dir())
            self.assertIsNone(game)
            with tempfile.TemporaryDirectory() as d:
                app.var_mod = app.var_game = field(d)
                self.assertEqual(gui.App._paths(app), (Path(d), Path(d)))
                self.assertEqual(app.cfg["mod_root"], str(Path(d)))

    def test_an_old_dot_disappears_on_loading(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "einstellungen.json"
            f.write_text(json.dumps({"mode": "anfaenger", "mod_root": ".", "game_root": ".", "mods": [{"path": ".", "name": "x", "kind": "beta"}]}), encoding="utf-8")
            with mock.patch.object(gui, "CONFIG_FILE", f), mock.patch.object(gui, "APP_DIR", Path(d)), mock.patch.object(locate, "settings", return_value={}):
                cfg = gui.load_config()
        self.assertEqual((cfg["mod_root"], cfg["game_root"], cfg["mods"]), ("", "", []))


class Launcher(unittest.TestCase):
    def test_what_is_switched_on(self):
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d)
            here = docs / "mod" / "stnh"
            here.mkdir(parents=True)
            (docs / "mod" / "a.mod").write_text(f'path="{here.as_posix()}"\n', encoding="utf-8")
            (docs / "dlc_load.json").write_text(json.dumps({"enabled_mods": ["mod/a.mod", "mod/../../x.mod", 5, "mod/weg.mod"]}), encoding="utf-8")
            with mock.patch.object(locate, "is_mod", lambda p: True):
                self.assertEqual(locate.active([docs, docs / "gibt_es_nicht"]), [here])
            (docs / "dlc_load.json").write_text("[]", encoding="utf-8")
            self.assertEqual(locate.active([docs]), [])

REAL_SETTINGS, REAL_EDITIONS = locate.settings, locate.editions

if __name__ == "__main__":
    unittest.main()
