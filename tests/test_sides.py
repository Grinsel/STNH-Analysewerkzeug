"""Beliebige Fassungen der Mod vergleichen (sides.py, Reiter „Mod-Versionen“). Start: python -m unittest discover tests"""
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import modnews  # noqa: E402
import role  # noqa: E402
import sides  # noqa: E402
import versions  # noqa: E402
import whichmod  # noqa: E402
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

    def test_every_folder_of_the_list_counts(self):
        d = self.folder()
        rows = [{"path": str(fill(d / n, "x")), "name": n, "kind": k} for n, k in (("a", "public"), ("b", "dev"), ("c", ""), ("e", "beta"), ("f", "beta"), ("g", "-"))] + [{"path": str(d / "weg"), "name": "weg", "kind": "release"}]
        got = sides.found({"mods": rows})
        self.assertEqual([(s.name, s.key, s.public) for s in got], [("a", sides.WORKSHOP, True), ("b", sides.DEV, False), ("c", sides.DEV, False), ("e", sides.BETA, False), ("f", sides.BETA, False)])
        rows[3]["name"] = rows[4]["name"] = "gleich"
        got = sides.look(sides.found({"mods": rows}))
        self.assertEqual(len({s.label() for s in got}), 5)
        got = sides.found({"mods": rows[:1]})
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
        self.assertEqual(len(stands), 3)                                        # andere Zweige nur auf Wunsch
        self.assertIn("feature/x: Reworked", s.stands(others=True)[2].label)
        self.assertEqual((stands[-1].sha, stands[-1].short, s.problem), ("", "22222222", ""))
        self.assertEqual(names(s.side(stands[1]), s.side(stands[0])), {("STH_a.1", "geändert")})
        self.assertEqual(names(s.side(stands[0]), s.side(stands[-1])), set())   # der Ordner ist genau dieser Stand
        dev = sides.Source(sides.DEV, self.repo).stands()
        self.assertRegex(dev[0].label, r"^\d{4}-\d\d-\d\d \d\d:\d\d  main: 22222222")

    def test_a_branch_without_the_mod_is_never_offered(self):
        git(self.repo, "checkout", "-q", "--orphan", "alt")
        git(self.repo, "rm", "-rfq", ".")
        (self.repo / "readme.txt").write_text("2019", encoding="utf-8")
        commit(self.repo, "Etwas ganz anderes")
        git(self.repo, "checkout", "-q", "main")
        self.assertFalse([x for x in sides.Source(sides.DEV, self.repo).stands(others=True) if "ganz anderes" in x.label])

    def test_two_threads_on_one_repo_see_everything(self):
        """Der zweite sah eine halbe Liste der Pakete, und der Verlauf hörte still auf."""
        git(self.repo, "gc", "-q")
        s = sides.Source(sides.BETA, self.repo)
        real, first, got = versions.MiniGit._open_packs, threading.Event(), {}

        def slow(there):
            first.set()
            time.sleep(0.3)
            return real(there)
        with mock.patch.object(versions.MiniGit, "_open_packs", staticmethod(slow)):
            s.repo                                                              # beide mit demselben Objekt
            two = [threading.Thread(target=lambda n=n: got.__setitem__(n, s.stands())) for n in range(2)]
            two[0].start()
            first.wait(5)
            two[1].start()
            for t in two:
                t.join()
        self.assertEqual([[x.short for x in got[n]] for n in range(2)], [["22222222", "11111111", "22222222"]] * 2)
        self.assertEqual(s.problem, "")

    def test_own_changes(self):
        s = sides.Source(sides.BETA, self.repo)
        self.assertIs(s.own_changes(), False)
        f = self.repo / "events" / "e.txt"
        old = f.read_bytes()
        f.write_bytes(old.replace(b"\n", b"\r\n"))                               # nur andere Zeilenenden
        self.assertIs(s.own_changes(), False)
        f.write_bytes(old.replace(b"two", b"owt"))                               # gleich groß
        self.assertIs(s.own_changes(), True)
        f.write_bytes(old)
        self.assertIs(s.own_changes(), False)
        extra = self.repo / "common" / "neu.txt"
        extra.write_text("a", encoding="utf-8")
        self.assertIs(s.own_changes(), True)
        extra.unlink()
        (self.repo / ".git" / "HEAD").write_text("ref: refs/heads/weg", encoding="utf-8")
        self.assertIsNone(s.own_changes())

    def test_a_missing_first_commit_is_a_problem_not_a_short_history(self):
        with self.assertRaises(KeyError):
            sides.Source(sides.BETA, self.repo).repo.history("0" * 40, 5)

    def test_after_a_pull(self):
        """Version und Datum gehören zum neuen Stand, auch wenn der Zweig gleich heißt und das Neue in einem Paket kam."""
        s = sides.Source(sides.BETA, self.repo)
        s.stands()
        old = whichmod.judge(self.repo).when
        fill(self.repo, "vier")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "4" * 8, "--date", "2030-01-01T12:00:00")
        with mock.patch.dict("os.environ", {"GIT_COMMITTER_DATE": "2030-01-01T12:00:00"}):
            git(self.repo, "commit", "-q", "--amend", "--no-edit")
        git(self.repo, "gc", "-q")
        self.assertGreater(whichmod.judge(self.repo).when, old)
        self.assertEqual(s.stands()[0].short, "44444444")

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
        app.cfg["mods"] = [{"path": str(v), "name": v.name, "kind": k.split("_")[0]} for k, v in found.items()]
        app.cfg.update(mod_beta="", mod_public="", dev_root="", release_root="", edition_of={})
        app.main.select(app.page_news)
        page.forget()
        page.refresh()
        self.wait(lambda: page.sources and all(p.now for p in page.pick.values()) and all(x.id in page.book.own for x in page.sources if x.repo))
        return page

    def choose(self, side, word):
        """Aufklappen und die Zeile antippen, in der das steht."""
        page = self.app.news_page
        page.pick[side].invoke()
        d = page.drop
        row = next(i for i in d.tree.get_children() if word in " ".join(map(str, d.tree.item(i, "values"))) and d.rows[i][0] == "stand")
        d.take(row)
        self.assertFalse(d.winfo_manager())

    def test_workshop_against_development(self):
        app = self.app
        dev = self.d / "SecretDevRepo"
        dev.mkdir()
        git(dev, "init", "-q", "-b", "main")
        fill(dev, "new")
        commit(dev, "Fix for the secret thing")
        app.repo.links = {"x": {"no": 7, "title": "Event broken", "names": ["sth_a.1"], "status": "behoben", "kind": "bug"}}
        page = self.open(public=fill(self.d / "workshop", "old"), dev=dev)
        role.keep(app.cfg)
        self.assertEqual([page._chosen(k)[0].key for k in ("old", "new")], [sides.WORKSHOP, sides.DEV])
        self.assertFalse(page.gone.winfo_manager())                            # ohne Beta geht es genauso, und niemand mahnt sie an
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
        self.assertNotIn("Beta", page.lbl_gone.cget("text"))
        self.assertIn("zwei Fassungen", page.lbl_gone.cget("text"))
        with mock.patch.object(app, "show_settings") as shown:
            next(w for w in page.gone.winfo_children() if w.winfo_class() == "TButton").invoke()
        shown.assert_called_once_with("folders")

    def betas(self):
        beta = self.d / "beta"
        beta.mkdir()
        git(beta, "init", "-q", "-b", "main")
        for n in range(1, 4):
            fill(beta, f"t{n}")
            commit(beta, f"{n}" * 8)
        return beta

    def test_one_folder_with_a_history_is_enough(self):
        page = self.open(beta=self.betas())
        self.assertFalse(page.gone.winfo_manager())
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["22222222", "33333333"])      # vorige gegen neueste
        self.assertIn("vorige", page.pick["old"].cget("text"))
        self.assertIn("neueste", page.pick["new"].cget("text"))
        self.choose("old", "11111111")
        page.run()
        self.wait(lambda: not self.app._busy)
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["11111111", "33333333"])
        self.assertTrue(page.changes)
        self.assertEqual(len(list((self.app.journal.base / "versionen").glob("*.txt"))), 1)
        page.forget()                                                                            # der Stand wird mitgemerkt
        page.refresh()
        self.wait(lambda: page.sources and all(p.now for p in page.pick.values()))
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["11111111", "33333333"])

    def test_slow_reading_never_swaps_what_is_compared(self):
        """Beide Seiten im selben Ordner: Der Verlauf wird einmal gelesen, und vorher lässt sich nichts vergleichen."""
        beta, real, calls = self.betas(), sides.Source.stands, []

        def slow(s, others=False):
            calls.append(s.id)
            time.sleep(0.4)
            return real(s, others)
        with mock.patch.object(sides.Source, "stands", slow):
            app, page = self.app, self.app.news_page
            app.cfg["mods"] = [{"path": str(beta), "name": "beta", "kind": "beta"}]
            app.cfg[page.PAIRS] = [[sides.locate.key(beta)] * 2]                                 # so stand es bis 1.297.0 da
            app.main.select(app.page_news)
            self.app.update()
            page.book.forget()
            time.sleep(0.6)
            calls.clear()
            page.forget()
            page.refresh()
            self.assertEqual(str(page.btn.cget("state")), "disabled")
            self.wait(lambda: all(p.now for p in page.pick.values()))
        self.assertEqual(len(calls), 1)
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["22222222", "33333333"])
        page.book.stands[page.now["old"].id].insert(0, sides.Stand("neu dazu", "9" * 40, "99999999"))      # die Liste ändert sich, die Auswahl nicht
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["22222222", "33333333"])

    def test_many_versions_a_with_b(self):
        app = self.app
        rows = {f"beta_{n}": fill(self.d / f"beta_{n}", f"t{n}") for n in range(12)}
        page = self.open(public=fill(self.d / "shop", "alt"), **rows)
        self.assertEqual(page._chosen("old")[0].key, sides.WORKSHOP)
        page.pick["old"].invoke()
        d = page.drop
        self.assertTrue(d.winfo_manager())
        d.var.set("beta_7")
        self.assertEqual([r[0] for r in d.rows.values()], ["head", "stand"])
        d._only()                                                                               # genau eine passt, Enter genügt
        self.assertEqual(page.now["old"].name, "beta_7")
        page.pick["old"].invoke()
        d.var.set("gibt es nicht")
        self.assertEqual([r[0] for r in d.rows.values()], ["none"])
        d.shut()
        self.assertEqual(page.now["old"].name, "beta_7")
        page._put({"old": page.pick["old"].key, "new": (sides.locate.key(rows["beta_3"]), "")})
        page.swap()
        self.assertEqual((page.now["old"].name, page.now["new"].name), ("beta_3", "beta_7"))
        page.run()
        self.wait(lambda: not app._busy)
        self.assertEqual([(c.name, c.state) for c in page.changes], [("STH_a.1", "geändert")])
        page.forget()
        page.refresh()
        self.wait(lambda: page.now["old"])
        self.assertEqual((page.now["old"].name, page.now["new"].name), ("beta_3", "beta_7"))     # das Paar wird gemerkt
        page._fill_pairs()
        self.assertIn("beta_3", page.btn_pairs.menu.entrycget(0, "label"))

    def test_a_new_beta_stands_there_by_itself(self):
        """Nach einem Pull steht die, die man kannte, gegen die neueste, auch wenn zuletzt etwas anderes verglichen wurde."""
        app, beta = self.app, self.betas()
        shop = fill(self.d / "shop", "alt")
        page = self.open(beta=beta, public=shop)
        self.choose("old", "veröffentlicht")
        page.run()
        self.wait(lambda: not app._busy)
        self.assertEqual(page.pairs()[0][0][0], sides.locate.key(shop))
        for n in "45":
            fill(beta, f"t{n}")
            commit(beta, n * 8)
        page.forget()
        page.refresh()
        self.wait(lambda: page.sources and all(p.now for p in page.pick.values()))
        self.assertEqual([page._chosen(k)[1].short for k in ("old", "new")], ["33333333", "55555555"])
        self.assertIn("Neue Beta 55555555 ist da.", page.lbl_tell.cget("text"))
        page.run()
        self.wait(lambda: not app._busy)
        page.forget()
        page.refresh()
        self.wait(lambda: page.sources and all(p.now for p in page.pick.values()))
        self.assertNotIn("Neue Beta", page.lbl_tell.cget("text"))

    def test_the_folder_itself_only_with_own_changes(self):
        beta = self.betas()
        page = self.open(beta=beta)
        page.pick["new"].invoke()
        words = lambda: [str(page.drop.tree.item(i, "values")[1]) for i in page.drop.tree.get_children()]
        self.assertEqual(words(), ["beta", "33333333", "22222222", "11111111"])
        page.drop.shut()
        fill(beta, "selbst geändert")
        page = self.open(beta=beta)
        self.assertEqual(page._chosen("new")[1].short, "33333333")                               # nie vorgewählt
        self.choose("new", "eigenen Änderungen")
        self.assertEqual(page._chosen("new")[1].sha, "")
        self.choose("old", "neueste")
        page.run()
        self.wait(lambda: not self.app._busy)
        self.assertEqual([c.name for c in page.changes], ["STH_a.1"])

    def test_the_same_on_both_sides_is_said_not_asked(self):
        page = self.open(beta=self.betas())
        self.choose("old", "neueste")
        self.assertEqual(str(page.btn.cget("state")), "disabled")
        self.assertIn("derselbe Stand", page.lbl_tell.cget("text"))
        with mock.patch("pages.messagebox.showinfo", side_effect=AssertionError("Fenster")):
            page.run()
        self.choose("old", "vorige")
        self.assertEqual(str(page.btn.cget("state")), "normal")

    def test_older_ones_and_other_branches(self):
        beta = self.betas()
        for n in range(8):
            fill(beta, f"x{n}")
            commit(beta, f"abcdef{n}{n}")
        git(beta, "checkout", "-q", "-b", "probe")
        fill(beta, "probe")
        commit(beta, "cafe1234")
        git(beta, "checkout", "-q", "main")
        self.app.cfg["role"] = role.DEV
        page = self.open(beta=beta)
        page.pick["new"].invoke()
        d = page.drop
        kinds = lambda: [r[0] for r in d.rows.values()]
        self.assertEqual(kinds(), ["head", *["stand"] * 5, "older"])
        d.take(next(i for i, r in d.rows.items() if r[0] == "older"))
        self.assertEqual(kinds(), ["head", *["stand"] * 11, "branches"])
        d.take(next(i for i, r in d.rows.items() if r[0] == "branches"))
        self.wait(lambda: d.book.others)
        self.assertEqual(kinds(), ["head", *["stand"] * 12])
        d.shut()
        self.app.cfg["role"] = role.TESTER
        page.pick["new"].invoke()
        d._all.add(page.now["new"].id)
        d.book.others.clear()
        d.fill()
        self.assertNotIn("branches", kinds())
        d.shut()

    def test_the_older_one_belongs_left_but_nothing_is_locked(self):
        import os
        old, new = fill(self.d / "alt", "a"), fill(self.d / "neu", "b")
        for p, at in ((old, 1_700_000_000), (new, 1_750_000_000)):
            (p / "interface").mkdir()
            (p / "interface" / "frontend.gui").write_text("x", encoding="utf-8")
            os.utime(p / "interface" / "frontend.gui", (at, at))
        page = self.open(beta_a=old, beta_b=new)
        page._put({"old": (sides.locate.key(new), ""), "new": (sides.locate.key(old), "")})
        self.assertIn("A ist neuer als B", page.lbl_tell.cget("text"))
        page.swap()
        self.assertNotIn("neuer", page.lbl_tell.cget("text"))

    def test_from_a_case_straight_to_its_places(self):
        app = self.app
        page = self.open(public=fill(self.d / "a", "alt"), beta=fill(self.d / "b", "neu", {"common/buildings/n.txt": "added = { }\n"}))
        app.compare_at("Mein Fall", ("sth_a.1",))
        self.wait(lambda: page.compared and not app._busy)
        self.assertEqual([c.name for c in page.shown], ["STH_a.1"])
        self.assertIn("Mein Fall", page.lbl_only.cget("text"))
        self.assertIn("nicht behoben", page.lbl_only.cget("text"))
        app.compare_at("Anderer", ("sth_z.9",))
        self.assertIn("nichts geändert", page.lbl_only.cget("text"))
        page.point("")
        self.assertEqual((len(page.shown), page.row_only.winfo_manager()), (len(page.changes), ""))


if __name__ == "__main__":
    unittest.main()
