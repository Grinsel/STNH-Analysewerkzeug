"""Nachmeldungen zu gemeldeten Fällen (followup.py). Nichts geht ins Internet. Start: python -m unittest discover tests"""
import io
import json
import sys
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases as cs  # noqa: E402
import english  # noqa: E402
import followup as fu  # noqa: E402
import retested  # noqa: E402
import signin  # noqa: E402
from appcase import AppCase, NoKey  # noqa: E402

POST, REPORT = "https://discord.com/channels/1/2/3", "https://github.com/Spock55000/stnh-reports/issues/12"


class Kinds(unittest.TestCase):
    def test_a_retest_is_not_a_follow_up(self):
        x = lambda by, forum: {"text": "t", "by": by, "forum": forum}
        for v, n, cell, said in (([], (0, 0, 0, 0), "", ""), ([x("retest", False)], (0, 0, 1, 1), "🔁 1 offen", "1 Nachtest ist noch nicht weitergegeben."), ([x("retest", True), x("", True), x("midas", True)], (2, 0, 1, 0), "🔁 1 · ➕ 2", ""),
                                 ([x("retest", False), x("retest", False), x("", False)], (1, 1, 2, 2), "🔁 2 offen · ➕ 1 offen", "2 Nachtests sind noch nicht weitergegeben. 1 Nachmeldung ist noch nicht hinausgegangen.")):
            got = fu.count(v)
            self.assertEqual((tuple(got.values()), fu.standing(**got), fu.unsent(got)), (n, cell, said))
        self.assertEqual([fu.kind(fu.clean([x(by, False)])[0]) for by in ("retest", "midas", "", "anderes")], ["Nachtest", "MIDAS", "Nachmeldung", "Nachmeldung"])


class TheList(unittest.TestCase):
    def test_old_and_broken_cases(self):
        self.assertEqual([fu.clean(x) for x in (None, "x", [1, {}, {"said": " "}])], [[]] * 3)
        x, = fu.clean([{"said": "a", "forum": "ja", "files": "x", "fremd": 1}])
        self.assertEqual((x["forum"], x["files"], "fremd" in x), (False, [], False))

    def test_what_still_waits(self):
        x = fu.clean([{"said": "a"}])[0]
        self.assertTrue(fu.is_open(x, POST) and fu.is_open(x | {"copied": True}, POST))      # kopiert ist nicht gesendet
        self.assertTrue(fu.is_open(x | {"repo": True}, POST))                               # im Forum fehlt sie noch
        self.assertFalse(fu.is_open(x | {"repo": True}, REPORT) or fu.is_open(x | {"forum": True}, POST))

    def test_text(self):
        self.assertEqual(fu.message("One\n\n- Two\n  * Three", "f97c0bb9", "common/a.txt:5"), "**Addendum** (f97c0bb9):\n- One\n- Two\n* Three\n- Where: `common/a.txt:5`")
        self.assertEqual(fu.message("x", ""), "**Addendum**:\n- x")

    def test_translation_keeps_what_is_protected(self):
        store = []
        masked = english.mask("Der Schlüssel `a_b` zeigt „Sprung“", store)
        self.assertEqual(english.unmask("The key ⟦0⟧ shows ⟦1⟧", english.marks(masked), store), "The key `a_b` shows „Sprung“")
        self.assertEqual([english.unmask(x, english.marks(masked), store) for x in ("The key ⟦0⟧", "", None, 5)], [""] * 4)
        self.assertFalse(english.worth("⟦0⟧ 12"))
        self.assertTrue(english.worth("Не хватает названия"))                                  # nicht nur lateinische Buchstaben
        store = []
        self.assertEqual((english.mask("Le texte « Signal » manque, «Сигнал» тоже", store), store), ("Le texte ⟦0⟧ manque, ⟦1⟧ тоже", ["« Signal »", "«Сигнал»"]))
        for code, name in (("ru", "German (or Russian)"), ("de", "German (or Finnish)"), ("en", "German (or Finnish)")):
            with mock.patch.object(english.lang, "current", code):
                self.assertIn(name, english.prompt({"title": "x"}))


class Following(AppCase):
    def setUp(self):
        super().setUp()
        self.file = self.case("2026-12-20_100000")
        self.app._load_case(self.file)

    def case(self, cid, **more):
        self.app.CASES.mkdir(exist_ok=True)
        f = self.app.CASES / f"{cid}.json"
        f.write_text(json.dumps({"when": "2026-12-20 10:00", "title": "Xindi fehlen", "desc": "Alt", "status": "gemeldet", "link": POST, "bugreport": {"vars": {"title": "Xindi fehlen"}}} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def saved(self, f=None):
        return json.loads((f or self.file).read_text(encoding="utf-8"))

    def write(self, w, text):
        self.app._set_text(w.txt, text)
        w.follow()

    def test_only_after_reporting(self):
        app, page = self.app, self.app.cases_page
        app.report_page.show_after()
        self.assertTrue(app.report_page.row_after.winfo_manager())
        draft = self.case("2026-12-21_100000", status="Entwurf", link="")
        page.fill()
        labels = lambda m: [m.entrycget(i, "label") for i in range(m.index("end") + 1) if m.type(i) == "command"]
        for f, want in ((self.file, True), (draft, False)):
            page.tree.selection_set(f.stem)
            page._show_bar()
            self.assertEqual((str(page.btn_add.cget("state")), fu.BUTTON in labels(page.menu())), ("normal", True) if want else ("disabled", False))
        self.assertIsNone(fu.show(app, draft.stem))
        app._load_case(draft)
        app.report_page.show_after()
        self.assertFalse(app.report_page.row_after.winfo_manager())

    def test_copied_is_not_sent_and_it_survives_a_restart(self):
        app, before = self.app, self.saved()
        w = fu.show(app, self.file.stem)
        self.write(w, "Auch auf der 3K Map")
        self.assertEqual(w.text(), "**Addendum** (aaaa1111):\n- Auch auf der 3K Map")
        w.btns[0].invoke()
        self.assertEqual(app.clipboard_get(), w.text())
        x, = self.saved()["adds"]
        self.assertEqual((x["copied"], x["forum"], x["repo"]), (True, False, False))
        page = app.cases_page
        self.assertIn("1", page.tree.set(self.file.stem, "adds"))
        page.cmb.current(page.filters.index(fu.OPEN))
        page.fill()
        self.assertEqual(page.tree.get_children(), (self.file.stem,))
        w.var_forum.set(True)
        w.ticked()
        page.fill()
        self.assertEqual(page.tree.get_children(), ())
        w.close()
        app.new_case()
        app._load_case(self.file)                                               # wie nach einem Neustart
        w = fu.show(app, self.file.stem)
        self.assertEqual(len(w.tree.get_children()), 1)
        w.choose(0)
        self.assertEqual((w.typed(), w.var_forum.get()), ("Auch auf der 3K Map", True))
        w.close()
        now = self.saved()
        self.assertEqual([now[k] for k in ("status", "link", "desc")], [before[k] for k in ("status", "link", "desc")])
        self.assertEqual(now["bugreport"]["vars"]["title"], "Xindi fehlen")

    def test_goes_to_its_case_while_another_is_open(self):
        app = self.app
        other = self.case("2026-12-21_100000", title="B")
        w = fu.show(app, other.stem)
        self.write(w, "Neu")
        w.close()
        self.assertEqual((self.saved(other)["adds"][0]["said"], "adds" in self.saved(), app.case_id(create=False)), ("Neu", False, self.file.stem))
        w = fu.show(app, other.stem)
        self.assertEqual(w.typed(), "Neu")                                      # die offene steht gleich da
        w.drop()                                                                # die Tests sagen Nein
        self.assertEqual(len(self.saved(other)["adds"]), 1)
        with mock.patch.object(fu.messagebox, "askyesno", lambda *a, **k: True):
            w.drop()
        self.assertNotIn("adds", self.saved(other))
        w.close()

    def test_own_words_in_the_preview_stay(self):
        w = fu.show(self.app, self.file.stem)
        self.write(w, "Neu")
        self.app._set_text(w.box, w.text().replace("- Neu", "- New"))
        w.look()
        self.assertFalse(w.btn_again.winfo_manager())
        self.write(w, "Neu und mehr")
        self.assertTrue(w.text().endswith("- New"))
        self.assertTrue(w.btn_again.winfo_manager())
        w.btn_again.invoke()
        self.assertTrue(w.text().endswith("- Neu und mehr"))
        w.close()

    def wait(self, ready):
        end = time.time() + 10
        while not ready() and time.time() < end:
            self.app.update()
            time.sleep(0.01)
        self.assertTrue(ready())

    def test_translated_by_the_local_ai_only(self):
        app = self.app
        w = fu.show(app, self.file.stem)
        self.write(w, "Das Schiff `a_b` ist nicht da")
        self.assertEqual(str(w.btn_tr.cget("state")), "disabled")               # ohne Modell bleibt der deutsche Text mit Hinweis
        self.assertIn("selbst übersetzen", w.lbl_hint.cget("text"))
        app._engines = (["klein"], False)
        app.cmb_model.set("klein")
        w.look()
        with mock.patch.object(english, "ask", lambda cfg, name, able, fields: {"text": fields["text"].replace("Das Schiff", "The ship").replace("ist nicht da", "is missing")}):
            w.btn_tr.invoke()
            self.wait(lambda: not w.busy)
        self.assertEqual(w.text(), "**Addendum** (aaaa1111):\n- The ship `a_b` is missing")
        self.assertEqual(self.saved()["adds"][0]["said"], "Das Schiff `a_b` ist nicht da")
        w.close()
        w = fu.show(app, self.file.stem)
        w.var_version.set("cccc3333")                                           # die Übersetzung bleibt, auch nach dem Schließen
        w.var_where.set("a.txt")
        w.follow()
        self.assertEqual(w.text(), "**Addendum** (cccc3333):\n- The ship `a_b` is missing\n- Where: `a.txt`")
        w.close()

    def test_into_the_repo_only_after_a_yes(self):
        app, sent = self.app, []
        account = signin.Account(NoKey("Test"))
        account.vault.kept = {"token": "x", "login": "Tester"}
        w = fu.Window(app, self.file.stem, account=account)
        self.assertFalse(w.btn_repo.winfo_manager())                            # dort gibt es keinen Bericht
        w.close()
        app._report = REPORT
        w = fu.Window(app, self.file.stem, account=account)
        self.write(w, r"C:\Users\Kirk\x.txt is empty" + "\nStatus: Fixed")
        with mock.patch.object(signin.Account, "ask", lambda s, url, data=None: sent.append((url, data))), mock.patch.object(cs, "me", lambda: "Kirk"):
            w.btn_repo.invoke()
            self.assertEqual((sent, self.saved()["adds"][0]["repo"]), ([], False))
            with mock.patch.object(fu.messagebox, "askyesno", lambda *a, **k: True):
                app._set_text(w.box, "Status: Fixed\n" + w.text())
                w.look()
                w.btn_repo.invoke()
                self.wait(lambda: not w.busy)
        (url, data), = sent
        self.assertTrue(url.endswith("/issues/12/comments"))
        self.assertNotIn("Kirk", data["body"])
        self.assertFalse([x for x in data["body"].splitlines() if x.lower().startswith("status:")])
        x, = self.saved()["adds"]
        self.assertEqual((x["repo"], x["forum"]), (True, False))
        w.close()

    def test_a_case_cannot_point_to_a_foreign_computer(self):
        app, far = self.app, "//fremd/freigabe/a.png"
        app._load_case(self.case("2026-12-22_100000", adds=[{"said": "x", "files": [far]}]))
        real = Path.is_file

        def is_file(p, *a, **k):
            self.assertNotIn("fremd", str(p))
            return real(p, *a, **k)
        with mock.patch.object(Path, "is_file", is_file):
            w = fu.show(app, "2026-12-22_100000")
            self.assertEqual((w.attached, w.files()), ([far], []))
            w.close()

    def test_no_player_name_leaves_with_a_save(self):
        app, sent = self.app, []
        app.app_dir = app.CASES.parent
        players = lambda: 'player=\n{\n\t{\n\t\tname="Kirk"\n\t\tcountry=0\n\t}\n}\n'
        good, odd = app.app_dir / "gut.sav", app.app_dir / "fremd.sav"
        for p, text in ((good, players()), (odd, 'name="Kirk"')):
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("meta", "x")
                z.writestr("gamestate", text)
        account = signin.Account(NoKey("Test"))
        account.vault.kept = {"token": "x", "login": "Tester"}
        app._report = REPORT

        def names(p):
            with zipfile.ZipFile(p) as z:
                inner = z.namelist()
                return b"Kirk" in (z.read("gamestate") if "gamestate" in inner else zipfile.ZipFile(io.BytesIO(z.read(inner[0]))).read("gamestate"))
        with mock.patch.object(fu.winhelp, "copy_files", side_effect=lambda files, hwnd: sent.append(files) or True), mock.patch.object(app.report_page, "_open", sent.append), mock.patch.object(fu.webbrowser, "open") as opened, \
                mock.patch.object(signin.Account, "ask", lambda s, url, data=None: {}), mock.patch.object(fu.messagebox, "askyesno", lambda *a, **k: True):
            for make in (lambda: fu.Window(app, self.file.stem, account=account), lambda: retested.Window(app, self.file.stem, account, works=True, version="aaaa1111")):
                w = make()
                self.wait(lambda: not w.busy)                                   # sieht zuerst still nach, was dieser Mensch dort darf
                if isinstance(w, fu.Window):
                    self.write(w, "New")
                w.attach([str(good), str(odd)])
                w.btn_files.invoke()
                self.assertIn("Nehme Spielernamen heraus", w.lbl.cget("text"))
                self.assertEqual(str(w.btn_files.cget("state")), "disabled")
                self.wait(lambda: not w.busy)
                got, = sent
                self.assertEqual([(p.name, names(p)) for p in got], [("gut.sav", False)])
                self.assertIn("fremd.sav", w.lbl.cget("text"))
                sent.clear()
                w.btn_repo.invoke()
                self.wait(lambda: opened.called and not w.busy)
                folder, = sent
                self.assertEqual([(p.name, names(p)) for p in folder.iterdir()], [("gut.zip", False)])
                self.assertIn("fremd.sav", w.lbl.cget("text"))
                sent.clear()
                opened.reset_mock()
                w.close()
        self.assertTrue(names(good) and names(odd))                             # die Originale bleiben

    def test_picture_is_kept_with_the_case(self):
        app = self.app
        pic = self.app.CASES.parent / "neu.png"
        pic.write_bytes(b"bild")
        w = fu.show(app, self.file.stem)
        self.write(w, "Neu")
        w.attach([str(pic)])
        self.assertTrue(w.btn_files.winfo_manager())
        pic.unlink()
        kept, = w.files()
        self.assertEqual((kept.read_bytes(), app.images, app.report_page.shots), (b"bild", [], []))      # nicht im Bericht
        self.write(w, "Siehe neu.png")
        self.assertIn("Siehe picture_1.png", w.outgoing())                      # hinaus geht weder im Text noch als Datei der alte Name
        sent = []
        with mock.patch.object(fu.winhelp, "copy_files", side_effect=lambda files, hwnd: sent.extend(files) or True):
            w.btn_files.invoke()
            self.wait(lambda: not w.busy)
        self.assertEqual([p.name for p in sent], ["picture_1.png"])
        w.close()


if __name__ == "__main__":
    unittest.main()
