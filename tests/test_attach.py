"""Bilder und Spielstände für das Berichte-Repo (attach.py). Nichts geht ins Internet, gh wird nie wirklich gestartet. Start: python -m unittest discover tests"""
import json
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import attach as a  # noqa: E402
import casereport  # noqa: E402
import cleansave  # noqa: E402
import report as rp  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase  # noqa: E402

PLAYERS = 'version="x"\nplayer=\n{\n\t\n\t{\n\t\tname="Käpt\\"n Kirk"\n\t\tcountry=0\n\t}\n\t{\n\t\tname="Spock"\n\t\tcountry=5\n\t}\n}\n'
REST = 'country=\n{\n\t0=\n\t{\n\t\tname="Spock"\n\t}\n}\n'      # außerhalb der Liste bleibt alles, wie es ist


def save(path, text=PLAYERS + REST, extra=None, meta='name="Undine"\n'):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("meta", meta)
        z.writestr("gamestate", text)
        if extra:
            z.writestr(extra, "x")
    return path


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)


class Saves(Case):
    def inside(self, p):
        with zipfile.ZipFile(p) as z:
            name, = z.namelist()
            inner = self.dir / "inner.sav"
            inner.write_bytes(z.read(name))
        with zipfile.ZipFile(inner) as z:
            return name, z.read("gamestate").decode("utf-8"), z.read("meta").decode("utf-8")

    def test_no_name_is_left_and_the_rest_is_the_same(self):
        src = save(self.dir / "a.sav", PLAYERS + REST + "x" * 3_000_000)
        before = src.read_bytes()
        self.assertEqual(a.clean_save(src, self.dir / "a.zip"), ['Käpt\\"n Kirk', "Spock"])
        name, text, meta = self.inside(self.dir / "a.zip")
        self.assertEqual((name, meta, src.read_bytes() == before), ("a.sav", 'name="Undine"\n', True))
        self.assertEqual(text, PLAYERS.replace('Käpt\\"n Kirk', "Player 1").replace("Spock", "Player 2") + REST + "x" * 3_000_000)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["a.sav", "a.zip", "inner.sav"])      # keine Reste

    def test_unknown_files_are_refused(self):
        odd = {"fehlt": REST, "ein Name zu wenig": PLAYERS.replace('name="Spock"\n\t\t', ""), "kein Ende": 'player=\n{\n\tname="x"\n\tcountry=1\n', "leer": "player=\n{\n}\n", "zu weit hinten": "y" * 5_000_000 + "\n" + PLAYERS}
        for what, text in odd.items():
            with self.assertRaises(a.Unknown, msg=what):
                a.clean_save(save(self.dir / "x.sav", text), self.dir / "x.zip")
            self.assertFalse((self.dir / "x.zip").exists(), what)
        with self.assertRaises(a.Unknown):
            a.clean_save(save(self.dir / "x.sav", extra="noch etwas"), self.dir / "x.zip")
        (self.dir / "x.sav").write_bytes(b"PK kaputt")
        with self.assertRaises(a.Unknown):
            a.clean_save(self.dir / "x.sav", self.dir / "x.zip")
        self.assertEqual([p.name for p in self.dir.iterdir()], ["x.sav"])


class ForTheClipboard(Case):
    def test_several(self):
        (self.dir / "b").mkdir()
        pic = self.dir / "a.png"
        pic.write_bytes(b"x")
        one, two, odd = save(self.dir / "autosave.sav"), save(self.dir / "b" / "autosave.sav"), save(self.dir / "fremd.sav", REST)
        before = [p.read_bytes() for p in (one, two, odd)]
        good, left = cleansave.several([one, pic, odd, two], self.dir / "out")
        self.assertEqual(([p.name for p in good], left), (["autosave.sav", "picture_1.png", "autosave.sav"], [odd]))
        for p in (good[0], good[2]):
            self.assertTrue(p.is_relative_to(self.dir / "out"))
            with zipfile.ZipFile(p) as z:
                self.assertNotIn(b"Kirk", z.read("gamestate"))
        self.assertEqual([p.read_bytes() for p in (one, two, odd)], before)
        self.assertNotEqual(cleansave.several([one], self.dir / "out")[0], good[:1])         # nie in einen alten Ordner
        plain = self.dir / "liste.csv"
        plain.write_bytes(b"x")
        self.assertEqual(cleansave.several([plain], self.dir / "neu"), ([plain], []))
        self.assertFalse((self.dir / "neu").exists())
        (copy,), _ = cleansave.several([pic], self.dir / "neu")
        self.assertEqual((copy.name, copy.read_bytes(), pic.read_bytes()), ("picture_1.png", b"x", b"x"))

    def test_the_name_of_a_picture_never_leaves(self):
        d = self.dir
        shots = [d / n for n in ("Bild von Max.png", "picture_1.png", "Handy.JPG")]
        for p in (*shots, d / "Max.webp"):
            p.write_bytes(p.name.encode())
        said = "See Bild von Max.png and `picture_1.png`, C:\\x\\handy.jpg. Max.webp shows it, not NichtHandy.jpg"
        r = casereport.compose({"title": "Bild von Max.png is wrong"}, {"problem": said}, False, screenshots=shots, files=[d / "Max.webp"])
        self.assertEqual((r.title, r.problem), ("picture_1.png is wrong", "See picture_1.png and `picture_2.png`, C:\\x\\picture_3.jpg. picture_4.webp shows it, not NichtHandy.jpg"))
        folder = rp.make_package(r, d / "paket")
        self.assertEqual({p.name: p.read_bytes() for p in rp.attachments(folder)}, {"picture_1.png": b"Bild von Max.png", "picture_2.png": b"picture_1.png", "picture_3.jpg": b"Handy.JPG", "picture_4.webp": b"Max.webp"})
        self.assertNotIn("Max", (folder / "bugreport.txt").read_text(encoding="utf-8"))
        kit = a.gather(r, d / "repo", 7)
        self.assertEqual(sorted(p.name for p in kit.files), ["picture_1.png", "picture_2.png", "picture_3.jpg", "picture_4.webp.zip"])
        with zipfile.ZipFile(kit.others[0]) as z:
            self.assertEqual(z.namelist(), ["picture_4.webp"])
        part = a.gather(rp.Report(screenshots=shots[1:]), d / "repo", 7, names=r.pictures)      # eines abgewählt: Die Nummern im Text stimmen weiter
        self.assertEqual([p.name for p in part.pictures], ["picture_2.png", "picture_3.jpg"])
        self.assertTrue(all(p.is_file() for p in shots))

    def test_a_save_in_other_packing(self):
        """Als .zip angehängt ginge ein Spielstand sonst mit Namen hinaus, im Paket und ins Berichte-Repo."""
        d = self.dir
        named = save(d / "a.sav")
        with zipfile.ZipFile(d / "mit.zip", "w") as z:
            z.write(named, "a.sav")
        a.clean_save(named, d / "ohne.zip")
        with zipfile.ZipFile(d / "anderes.zip", "w") as z:
            z.writestr("error.log", "x")
        with zipfile.ZipFile(d / "lose.zip", "w") as z:
            z.writestr("x/gamestate", PLAYERS)
        with zipfile.ZipFile(d / "tief.zip", "w") as z:
            z.write(d / "mit.zip", "mit.zip")
        (d / "kaputt.zip").write_bytes(b"PK")
        files = [d / f"{n}.zip" for n in ("mit", "ohne", "anderes", "lose", "tief", "kaputt")]
        self.assertEqual([cleansave.bare(p) for p in files], [False, True, True, False, False, False])
        left = []
        folder = rp.make_package(rp.Report(title="T", files=files), d / "paket", left=left)
        self.assertEqual((sorted(p.name for p in rp.attachments(folder)), len(left)), (["anderes.zip", "ohne.zip"], 4))
        kit = a.gather(rp.Report(files=files), d / "repo", 7)
        self.assertEqual((sorted(p.name for p in kit.files), len(kit.left)), (["anderes.zip", "ohne.zip"], 4))

    def test_strict(self):
        kit = a.gather(rp.Report(saves=[save(self.dir / "gut.sav"), save(self.dir / "fremd.sav", REST)]), self.dir / "out", 7, strict=True)
        self.assertEqual(([p.name for p in kit.folder.iterdir()], kit.page, len(kit.left)), (["gut.zip"], [], 1))


class Folder(Case):
    def test_only_what_github_takes(self):
        d = self.dir
        for name in ("Bild von Max.png", "b.webp", "liste.csv", "text.yml", "minidump.dmp", "groß.jpg"):
            (d / name).write_bytes(b"x")
        with zipfile.ZipFile(d / "absturz.zip", "w") as z:
            z.writestr("minidump.dmp", "x")
        good, odd, linked = save(d / "gut.sav"), save(d / "fremd.sav", REST), save(d / "verlinkt.sav")
        with mock.patch.object(a, "MOST_PICTURE", 1):
            (d / "groß.jpg").write_bytes(b"xx")
            kit = a.gather(rp.Report(screenshots=[d / "Bild von Max.png", d / "groß.jpg", d / "b.webp"], saves=[good, odd, linked], save_links={linked: "x"}, files=[d / n for n in ("liste.csv", "text.yml", "minidump.dmp", "absturz.zip", "weg.txt")]), d / "out", 7)
        self.assertEqual(sorted(p.name for p in kit.folder.iterdir()), sorted(p.name for p in kit.files))
        self.assertEqual([p.name for p in kit.pictures], ["picture_1.png"])
        self.assertEqual(sorted(p.name for p in kit.others), ["fremd.sav", "gut.zip", "liste.csv", "picture_3.webp.zip", "text.yml.txt"])
        self.assertEqual(kit.page, ["fremd.sav"])            # hier nicht bereinigt: über die Seite
        self.assertEqual(sorted(x.split(" (")[0] for x in kit.left), ["absturz.zip", "groß.jpg", "minidump.dmp", "weg.txt"])
        self.assertTrue(all((d / n).exists() for n in ("minidump.dmp", "groß.jpg", "gut.sav")))
        self.assertNotEqual(a.gather(rp.Report(), d / "out", 7).folder, kit.folder)      # nie in einen alten Ordner

    def test_from_a_stored_case(self):
        self.assertEqual([a.clean(x) for x in (None, [], {"no": "5", "names": []}, {"no": 5, "names": "x"})], [{}] * 4)
        self.assertEqual((a.due(5, []), a.clean(a.due(5, ["a"]))), ({}, {"no": 5, "names": ["a"], "folder": "", "done": False}))


class GithubCli(Case):
    def test_only_a_version_that_can(self):
        for said, want in (("  --attach file", True), ("  -b, --body text", False)):
            with mock.patch.object(a.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, said, "")) as run:
                cli = a.Cli("C:/x/gh.exe")
                self.assertEqual((cli.can(), cli.can(), run.call_count), (want, want, 1))
                self.assertNotIn("GH_TOKEN", run.call_args.kwargs["env"])
        with mock.patch.object(a.Cli, "find", staticmethod(lambda: "")):
            self.assertFalse(a.Cli().can())

    def test_the_access_is_only_in_the_environment(self):
        cli, pics = a.Cli("C:/x/gh.exe"), [Path("picture_1.png"), Path("picture_2.png")]
        with mock.patch.dict(a.os.environ, {"GH_HOST": "boese.example", "GITHUB_TOKEN": "alt"}), mock.patch.object(a.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "bad credentials ghu_geheim\nmehr")) as run:
            why = cli.send(12, pics, "ghu_geheim")
        args, env = run.call_args.args[0], run.call_args.kwargs["env"]
        self.assertEqual(args, ["C:/x/gh.exe", "issue", "comment", "12", "--repo", signin.REPO, "--attach", "picture_1.png", "--attach", "picture_2.png"])
        self.assertEqual((env["GH_TOKEN"], "GH_HOST" in env, "GITHUB_TOKEN" in env, run.call_args.kwargs.get("shell")), ("ghu_geheim", False, False, None))
        self.assertEqual(why, "bad credentials …")
        with mock.patch.object(a.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)):
            self.assertIn("nicht geantwortet", cli.send(12, pics, "ghu_geheim"))

    def test_never_from_the_current_folder(self):
        name = "gh.exe" if sys.platform == "win32" else "gh"
        (self.dir / name).write_bytes(b"x")
        with mock.patch.dict(a.os.environ, {"PATH": a.os.pathsep.join([".", "", "relativ"]), "ProgramFiles": str(self.dir / "nichts")}):
            self.assertEqual(a.Cli.find(), "")
        with mock.patch.dict(a.os.environ, {"PATH": str(self.dir)}):
            self.assertEqual(a.Cli.find(), str(self.dir / name))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.app_dir = app.CASES.parent
        app.CASES.mkdir(exist_ok=True)
        self.pic, self.sav = app.app_dir / "bild.png", save(app.app_dir / "a.sav")
        self.pic.write_bytes(b"x")
        self.opened = []
        for target, name, value in ((app.report_page, "_open", self.opened.append), (a.webbrowser, "open", self.opened.append)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)

    def case(self, n):
        f = self.app.CASES / f"2026-12-01_10000{n}.json"
        f.write_text(json.dumps({"when": "x", "title": f"Fall {n}", "desc": "x", "status": "gemeldet", "link": "https://discord.com/channels/1/2", "due": a.due(40 + n, ["bild.png", "a.sav"]),
                                 "bugreport": {"vars": {"title": "x"}, "txt": {}, "shots": [str(self.pic)], "saves": [str(self.sav)]}}), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def wait(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(.01)
        self.assertTrue(ready())

    def test_the_list_of_what_is_missing(self):
        f, g = self.case(1), self.case(2)
        self.app._load_case(g)
        w = a.Window(self.app, self.app, mock.Mock(login=""), a.Cli("x"))
        self.assertEqual(len(w.tree.get_children()), 2)
        self.assertFalse(w.btn_pictures.winfo_manager())
        w.tree.selection_set(f.stem)
        w.folder()
        self.wait(lambda: self.opened and not w.busy)
        folder, = self.opened
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["a.zip", "picture_1.png"])
        w.folder()                                                              # derselbe Ordner, nicht noch einer
        self.assertEqual(self.opened, [folder, folder])
        w.report()
        self.assertTrue(self.opened[-1].endswith("/issues/41"))
        w.done()
        self.assertEqual((w.tree.get_children(), json.loads(f.read_text(encoding="utf-8"))["due"]["done"]), ((g.stem,), True))
        w.tree.selection_set(g.stem)
        w.done()                                                                # auch der offene Fall
        self.assertTrue(json.loads(g.read_text(encoding="utf-8"))["due"]["done"])
        w.destroy()
        w = a.Window(self.app, self.app, mock.Mock(login=""), a.Cli("x"))
        self.assertEqual(w.tree.get_children(), ())                             # bleibt gemerkt
        w.destroy()

    def test_pictures_only_with_gh_and_only_the_chosen_ones(self):
        f, sent = self.case(1), []
        cli = mock.Mock(can=lambda: True, send=lambda no, pics, key: sent.append((no, [p.name for p in pics], key)) or "")
        w = a.Window(self.app, self.app, mock.Mock(login="T", may_push=lambda: True, key=lambda: "k"), cli)
        self.wait(lambda: w.btn_pictures.winfo_manager())
        w.tree.selection_set(f.stem)
        w.pictures()
        p, = [x for x in w.winfo_children() if isinstance(x, a.Pictures)]
        v, = p.choice.vars.values()
        self.assertFalse([b for row in p.choice.winfo_children() for b in row.winfo_children() if "Button" in b.winfo_class() or b.winfo_class() == "TCheckbutton" if "bild.png" in str(b.cget("text"))])      # Knöpfe stehen im Protokoll
        v.set(False)
        p.send()
        self.assertEqual(sent, [])
        v.set(True)
        p.send()
        self.wait(lambda: not p.winfo_exists())
        self.assertEqual(sent, [(41, ["picture_1.png"], "k")])
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["due"]["names"], ["a.sav"])      # der Spielstand fehlt noch
        w.destroy()


if __name__ == "__main__":
    unittest.main()
