"""Meine Fassungen der Mod: nur die Rechnung (modlist.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import gui  # noqa: E402
import locate  # noqa: E402
import modlist as ml  # noqa: E402
import whichmod as wm  # noqa: E402


class Lists(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name).resolve()
        self.addCleanup(lambda: (locate.choose({}), wm.apart.clear()))

    def folder(self, name: str, mod: bool = True) -> str:
        p = self.d / name
        for sub in ("common", "events", "localisation") if mod else ():
            (p / sub).mkdir(parents=True, exist_ok=True)
        for i in range(22 if mod else 0):
            (p / "events" / f"STH_{i}.txt").touch()
        p.mkdir(parents=True, exist_ok=True)
        return str(p)

    def test_settings_from_before_give_the_same_folders_and_kinds(self):
        shop = self.folder("steamapps/workshop/content/281990/688086068")
        a, b, c, e = (self.folder(n) for n in ("beta", "dev", "raus", "andere"))
        old = {"mod_root": a, "mod_beta": a, "mod_public": shop, "dev_root": b, "release_root": c, "edition_of": {locate.key(e): "public"}, "theme": "light"}
        got = ml.rows(old)
        self.assertEqual({locate.key(x["path"]): x["kind"] for x in got}, {locate.key(p): k for p, k in ((a, wm.BETA), (shop, wm.PUBLIC), (b, wm.DEV), (c, wm.RELEASE), (e, wm.PUBLIC))})
        back = ml.derive(old, got)
        self.assertEqual({k: back[k] for k in ("mod_beta", "mod_public", "dev_root", "release_root")}, {k: old[k] for k in ("mod_beta", "mod_public", "dev_root", "release_root")})
        self.assertEqual({x["name"] for x in got}, {"beta", "Workshop", "dev", "raus", "andere"})

    def test_the_file_is_copied_once_before_the_change(self):
        a = self.folder("beta")
        (Path(a) / "interface").mkdir()
        f = self.d / "einstellungen.json"
        raw = json.dumps({"mod_root": a, "mod_beta": a, "mode": "experte"})
        f.write_text(raw, encoding="utf-8")
        with mock.patch.object(gui, "CONFIG_FILE", f), mock.patch.object(gui.locate, "settings", lambda cfg: {}):
            cfg = gui.load_config()
            keep = self.d / "einstellungen_vor_fassungen.json"
            self.assertEqual((keep.read_text(encoding="utf-8"), [x["kind"] for x in cfg["mods"]], cfg["mod_root"]), (raw, [wm.BETA], a))
            gui.save_config(cfg)
            gui.load_config()
            self.assertEqual(keep.read_text(encoding="utf-8"), raw)
            self.assertEqual(gui.load_config()["mods"], cfg["mods"])

    def test_the_development_state_wins(self):
        a = self.folder("x")
        self.assertEqual([x["kind"] for x in ml.rows({"mod_beta": a, "dev_root": a})], [wm.DEV])
        self.assertEqual(ml.rows({"mods": [{"path": a, "kind": "unsinn"}, {"path": ""}, 7, {"path": a.upper(), "kind": "beta"}]}), [{"path": a, "name": "x", "kind": ""}])

    def test_without_an_answer_it_is_not_public(self):
        a, b, c = (self.folder(n) for n in "abc")
        cfg = {"mods": [{"path": a, "kind": ""}, {"path": b, "kind": wm.DEV}, {"path": c, "kind": wm.BETA}]}
        wm.keep(cfg)
        self.assertEqual([bool(wm.set_apart(p)) for p in (a, b, c)], [True, True, False])
        self.assertEqual({locate.key(p) for p in ml.secret(cfg)}, {locate.key(a), locate.key(b)})

    def test_search(self):
        for n in ("eins", "tief/er/zwei", ".git/drei", "eins/darin", "1/2/3/4/5/6/zuweit"):
            self.folder("oben/" + n)
        self.folder("oben/leer", False)
        got = []
        n = ml.search(self.d / "oben", got.append)
        self.assertEqual(sorted(p.name for p in got), ["eins", "zwei"])
        self.assertGreater(n, 5)
        got.clear()
        ml.search(self.d / "oben", got.append, stop=lambda: len(got) == 1)
        self.assertEqual(len(got), 1)
        self.assertEqual(ml.search(self.d / "gibt es nicht", got.append), 1)


if __name__ == "__main__":
    unittest.main()
