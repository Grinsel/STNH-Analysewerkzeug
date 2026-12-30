"""Beliebige Fassungen der Mod vergleichen (sides.py, Reiter „Mod-Versionen“). Start: python -m unittest discover tests"""
import shutil
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
from appcase import AppCase  # noqa: E402

EVENT = "country_event = {{\n\tid = STH_a.1\n\ttitle = {}\n}}\n"


def fill(root: Path, title: str, more: dict[str, str] | None = None, ends: str = "\n") -> Path:
    for rel, text in {"events/e.txt": EVENT.format(title), "common/buildings/b.txt": "my_building = {\n\tcost = 5\n}\n", "localisation/english/x_l_english.yml": 'l_english:\n KEY_X:0 "x"\n', **(more or {})}.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8", newline=ends)
    return root


def git(root: Path, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "core.autocrlf=false", *args], cwd=root, check=True, capture_output=True)


def commit(root: Path, subject: str):
    git(root, "add", "-A")
    git(root, "commit", "-qm", subject)


def names(a, b):
    changes, _ = modnews.between(a, b)
    return {(c.name, c.state) for c in changes}


class Temp:
    def folder(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        return Path(tmp.name)


class TwoFolders(Temp, unittest.TestCase):
    def test_without_git(self):
        d = self.folder()
        a, b = fill(d / "a", "old"), fill(d / "b", "new", {"common/buildings/c.txt": "added = {\n\tx = 1\n}\n"}, ends="\r\n")
        self.assertEqual(names(sides.Folder(a), sides.Folder(b)), {("STH_a.1", "geändert"), ("added", "neu")})      # andere Zeilenenden zählen nicht
        self.assertEqual(names(sides.Folder(b), sides.Folder(a)), {("STH_a.1", "geändert"), ("added", "entfernt")})
        self.assertEqual(names(sides.Folder(a), sides.Folder(a)), set())

    def test_what_is_missing(self):
        d = self.folder()
        got = sides.found({"public": str(fill(d / "a", "x"))}, {"dev_root": str(fill(d / "b", "x")), "release_root": str(d / "weg")})
        self.assertEqual([(s.key, s.public) for s in got], [(sides.WORKSHOP, True), (sides.DEV, False)])
        self.assertEqual((sides.missing(got, False), sides.missing(got, True)), ([sides.BETA], [sides.RELEASE, sides.BETA]))
        self.assertEqual([(s.sha, s.short) for s in got[0].stands()], [("", "")])


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class WithGit(Temp, unittest.TestCase):
    def setUp(self):
        self.d = self.folder()
        self.repo = self.d / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        for n, title in enumerate(("one", "two")):
            fill(self.repo, title)
            commit(self.repo, f"{n + 1}" * 8)
        git(self.repo, "checkout", "-q", "-b", "feature/x")
        fill(self.repo, "three")
        commit(self.repo, "Reworked the event")
        git(self.repo, "checkout", "-q", "main")

    def test_two_stands_of_one_history(self):
        s = sides.Source(sides.BETA, self.repo)
        stands = s.stands()
        self.assertEqual([x.short for x in stands][:2], ["22222222", "11111111"])
        self.assertIn("feature/x: Reworked", stands[2].label)                   # Zweige stehen dabei
        self.assertEqual((stands[-1].sha, stands[-1].short, s.problem), ("", "22222222", ""))
        self.assertEqual(names(s.side(stands[1]), s.side(stands[0])), {("STH_a.1", "geändert")})
        self.assertEqual(names(s.side(stands[0]), s.side(stands[-1])), set())   # der Ordner ist genau dieser Stand
        dev = sides.Source(sides.DEV, self.repo).stands()
        self.assertRegex(dev[0].label, r"^\d{4}-\d\d-\d\d \d\d:\d\d  main: 22222222")

    def test_a_folder_against_a_history(self):
        other = fill(self.d / "workshop", "one", ends="\r\n")
        s = sides.Source(sides.DEV, self.repo)
        stands = s.stands()
        self.assertEqual(names(sides.Folder(other), s.side(stands[1])), set())
        self.assertEqual(names(sides.Folder(other), s.side(stands[0])), {("STH_a.1", "geändert")})

    def test_packed_and_a_second_working_folder(self):
        two = self.d / "zwei"
        git(self.repo, "worktree", "add", "-q", str(two), "feature/x")
        git(self.repo, "pack-refs", "--all")
        git(self.repo, "gc", "-q")
        s = sides.Source(sides.DEV, two)
        self.assertIn("feature/x: Reworked", s.stands()[0].label)
        self.assertEqual(s.problem, "")
        self.assertEqual(names(sides.Folder(two), s.side(s.stands()[0])), set())

    def test_names_never_lead_out_of_the_repo(self):
        repo = sides.Source(sides.WORKSHOP, self.repo).repo
        for name in ("//evil.example/share/x", "\\\\evil.example\\share", "refs/../../../x", "C:/x", "refs/heads/C:/x"):
            self.assertRaises(KeyError, repo.ref, name)
        self.assertEqual(len(repo.ref("refs/heads/feature/x")), 40)

    def test_git_is_not_started_for_a_repo_that_points_elsewhere(self):
        import versions
        self.assertTrue(versions.own(self.repo / ".git"))
        self.assertTrue(versions.recent_versions(self.repo))
        (self.repo / ".git" / "objects" / "info").mkdir(exist_ok=True)
        (self.repo / ".git" / "objects" / "info" / "alternates").write_text("//evil.example/share\n", encoding="utf-8")
        with mock.patch("versions.subprocess.run", side_effect=AssertionError("git gestartet")):
            self.assertEqual(versions.recent_versions(self.repo)[0][0], "22222222")      # der eigene Teil ist weiter lesbar

    def test_a_broken_history_leaves_the_folder(self):
        (self.repo / ".git" / "HEAD").write_text("ref: refs/heads/gibtsnicht", encoding="utf-8")
        s = sides.Source(sides.BETA, self.repo)
        with mock.patch("versions.recent_versions", return_value=[]):
            self.assertEqual([x.sha for x in s.stands()], [""])
        self.assertIn("nicht lesbar", s.problem)


class Summary(Temp, unittest.TestCase):
    def test_short_english_and_honest(self):
        d = self.folder()
        a, b = sides.Folder(fill(d / "a", "old")), sides.Folder(fill(d / "b", "new", {"common/buildings/c.txt": "added = {\n\tx = 1\n}\n"}))
        between = sides.Folder(fill(d / "c", "new"))
        ch, _ = modnews.between(a, b)
        rows = [{"no": 7, "title": "Event broken", "names": ["sth_a.1"], "status": "behoben", "kind": "bug"}, {"no": 8, "title": "Other", "names": ["sth_a.1"], "status": "gemeldet", "kind": "bug"},
                {"no": 9, "title": "Elsewhere", "names": ["sth_z.9"], "status": "behoben", "kind": "bug"}, {"no": 10, "title": "Idea", "names": ["sth_a.1"], "kind": "suggestion"}]
        hit = sides.touched(ch, rows)
        self.assertEqual([r["no"] for r, _ in hit], [7, 8])
        only = sides.not_yet(ch, between)
        self.assertEqual({ch[i].name for i in only}, {"added"})                 # das Event ist in der Beta schon so
        text = sides.summary(ch, "Workshop", "development", hit, ("development",), only)
        for part in ("Not public: development", "1 added, 1 changed, 0 removed", "**New:** `added`", "not in the beta yet:** `added`", "#7 Event broken", "Changed does not mean fixed"):
            self.assertIn(part, text)
        self.assertLess(text.index("#7"), text.index("#8"))
        self.assertNotRegex(text, "[äöüß]")
        self.assertNotIn("Not public", sides.summary(ch, "a", "b", []))


@unittest.skipUnless(shutil.which("git"), "git fehlt")
class InTheTool(Temp, AppCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(role.keep, {})
        self.d = self.folder()
        self.app.deiconify()

    def wait(self, done):
        end = time.time() + 20

        def poll():
            self.app.quit() if done() or time.time() > end else self.app.after(10, poll)
        self.app.after(0, poll)
        self.app.mainloop()
        self.assertTrue(done())
        self.app.update()

    def open(self, **found):
        app, page = self.app, self.app.news_page
        p = mock.patch.object(type(app), "editions", lambda s: {k: str(v) for k, v in found.items()})
        p.start()
        self.addCleanup(p.stop)
        app.main.select(app.page_news)
        page.sources = []
        page.refresh()
        self.wait(lambda: page.sources)
        return page

    def test_workshop_against_development(self):
        app = self.app
        dev = self.d / "SecretDevRepo"
        dev.mkdir()
        git(dev, "init", "-q", "-b", "main")
        fill(dev, "new")
        commit(dev, "Fix for the secret thing")
        app.cfg.update(role=role.DEV, dev_root=str(dev))
        role.keep(app.cfg)
        app.repo.links = {"x": {"no": 7, "title": "Event broken", "names": ["sth_a.1"], "status": "behoben", "kind": "bug"}}
        page = self.open(public=fill(self.d / "workshop", "old"))
        self.assertEqual([page._chosen(k)[0].key for k in ("old", "new")], [sides.WORKSHOP, sides.DEV])
        self.assertTrue(page.gone.winfo_ismapped())
        self.assertIn("Beta", page.lbl_gone.cget("text"))
        page.run()
        self.wait(lambda: not app._busy)
        self.assertEqual([(c.name, c.state) for c in page.changes], [("STH_a.1", "geändert")])
        self.assertIn("Bericht #7: Event broken", page.tree.set("0", "hint"))
        self.assertEqual([str(c) for c in page.tree["columns"]][:2], ["first", "hint"])
        m = page.tree.table.extra
        menu = tk.Menu(app, tearoff=False)
        with mock.patch("postlink.webbrowser.open") as opened:
            m(menu, "0")
            menu.invoke(0)
            app.deiconify()
            app.update()
            x, y, w, h = page.tree.bbox("0", "hint")
            for what, at in (("ButtonPress", 1000), ("ButtonRelease", 1010), ("ButtonPress", 1050), ("ButtonRelease", 1060)):      # daraus macht Tk den Doppelklick
                page.tree.event_generate(f"<{what}-1>", x=x + 5, y=y + 5, time=at)
        self.assertEqual({str(c.args[0]).rpartition("/")[2] for c in opened.call_args_list}, {"7"})
        self.assertEqual(opened.call_count, 2)
        self.assertIn("Geändert heißt nicht behoben", page.txt.get("1.0", "end"))
        self.assertFalse((app.journal.base / "versionen").exists())             # vom Entwicklungsstand bleibt nichts liegen
        page.tree.selection_set("0")
        app.update()
        log = "".join(line for _, line in app.activity.since(0)[0])
        for word in ("secret thing", "SecretDevRepo", "STH_a.1"):
            self.assertNotIn(word, log)
        with mock.patch("pages.messagebox.askyesno", return_value=False) as asked, mock.patch.object(app, "copy_str") as copied:
            page.btn_copy.invoke()
            self.assertIn("Entwicklungsstand", asked.call_args[0][1])
            self.assertFalse(copied.called)
            asked.return_value = True
            page.btn_copy.invoke()
        self.assertIn("**STNH: Workshop", copied.call_args[0][0])
        self.assertNotIn("secret", copied.call_args[0][0].lower())

    def test_nothing_to_compare_says_which_folder_is_missing(self):
        app = self.app
        page = self.open(public=fill(self.d / "workshop", "old"))
        self.assertIn("Beta", page.lbl_gone.cget("text"))
        self.assertIn("zwei Fassungen", page.lbl_gone.cget("text"))
        with mock.patch.object(app, "show_settings") as shown:
            next(w for w in page.gone.winfo_children() if w.winfo_class() == "TButton").invoke()
        shown.assert_called_once_with("folders")

    def test_the_beta_is_set_as_before(self):
        beta = self.d / "beta"
        beta.mkdir()
        git(beta, "init", "-q", "-b", "main")
        for n in range(1, 4):
            fill(beta, f"t{n}")
            commit(beta, f"{n}" * 8)
        page = self.open(beta=beta)
        self.assertFalse(page.gone.winfo_manager())
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["22222222", "33333333"])
        page.cmb_old.current(0)
        page.cmb_new.current(2)                                                 # verkehrt herum gewählt
        page.run()
        self.wait(lambda: not self.app._busy)
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["11111111", "33333333"])
        self.assertEqual(len(list((self.app.journal.base / "versionen").glob("*.txt"))), 1)


if __name__ == "__main__":
    unittest.main()
