"""Ganze Wege, wie ein Mensch sie geht, und was dabei dazwischenkommt (G338). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402
import cases as cs  # noqa: E402
import lang  # noqa: E402
import look  # noqa: E402
import online  # noqa: E402
import reposync  # noqa: E402
import role  # noqa: E402
import start  # noqa: E402
from appcase import AppCase  # noqa: E402

REPORT = "https://github.com/Spock55000/stnh-reports/issues/77"


class Way(AppCase):
    def settle(self, seconds=.3):
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            time.sleep(.01)

    def case(self, n, **more):
        f = self.app.CASES / f"2026-12-0{n}_100000.json"
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps({"title": f"Fall {n}", "desc": f"Text {n}", "status": "gemeldet", "bugreport": {"vars": {"title": f"Fall {n}"}, "txt": {}}} | more), encoding="utf-8")
        return f.stem

    def question(self, no=77, text="Which empire did you play?"):
        rows = [{"number": no, "kind": "bug", "title": "x", "status": "question", "reporter": "me", "edition": "beta", "created": "2026-12-31", "tags": ["Bug"], "history": [], "notes": [{"by": "Kira", "team": True, "date": "2026-12-31", "text": f"Status: Question\n\n{text}"}]}]
        reposync._quietly(self.app, rows, "01.01.2027")


class Player(Way):
    def test_a_question_from_the_team_reaches_a_beginner(self):
        app = self.app
        case = self.case(1, link=REPORT, report=REPORT, sent=True)
        app.set_role(role.PLAYER)
        app.set_mode("anfaenger")
        app.refresh_cases()
        self.question()
        (title, said, go), = start.waiting(app)
        self.assertEqual((title, said), ("1 Rückfrage", "Fall 1"))                          # nicht „Neuigkeiten im Berichte-Repo“
        go()
        self.settle()
        self.assertEqual((app.case_id(), app.easy_at()), (case, "cases"))
        self.assertTrue(app._devtalk.winfo_exists())
        self.assertIn("Which empire did you play?", app._dialog[-1]["q"])
        self.assertEqual(app.beginner.list_page.tree.set(case, "status"), "Rückfrage")
        n = len(app._dialog)
        app._devtalk.close()
        app.answer_team(next(c for c in app.known_cases if c.id == case))                   # noch einmal: nichts doppelt
        self.assertEqual(len(app._dialog), n)

    def test_the_question_of_somebody_else_is_not_mine(self):
        app = self.app
        self.case(1, link=REPORT, report=REPORT, sent=False)                                # nur aus dem Berichte-Repo geholt
        app.refresh_cases()
        self.question()
        self.assertEqual(reposync.asked(app), set())

    def test_news_never_open_the_expert_window_for_a_beginner(self):
        app = self.app
        app.set_mode("anfaenger")
        app.cases_page.news = 2
        (title, _, go), = start.waiting(app)
        with mock.patch.object(reposync, "Window", side_effect=AssertionError("nichts für Anfänger")):
            go()
        self.assertEqual(app.easy_at(), "cases")


    def test_after_reporting_nothing_asks_for_the_first_step_again(self):
        app, b = self.app, self.app.beginner
        case = self.case(1, link=REPORT, report=REPORT, sent=True)
        app.set_mode("anfaenger")
        app.refresh_cases()
        app.open_case_file(app.CASES / f"{case}.json")
        app.show_easy("case")
        b.go(3)
        b._tick()
        self.assertIn("77", b.lbl_done.cget("text"))
        self.assertEqual((str(b.btn_step.cget("style")), str(b.btn_tell.cget("state"))), ("TButton", "disabled"))
        app.new_case() if hasattr(app, "new_case") else b.new()
        b._tick()
        self.assertEqual((str(b.btn_step.cget("style")), str(b.btn_tell.cget("state"))), ("Accent.TButton", "normal"))

    def test_the_bar_follows_to_my_reports(self):
        app = self.app
        app.deiconify()
        app.set_mode("anfaenger")
        app.show_easy("case")
        self.settle()
        with mock.patch.object(app.area_bar, "later", wraps=app.area_bar.later) as later:
            app.beginner.show_list()                                                        # so endet „✓ Bericht abschließen“
        self.assertTrue(later.called)
        self.assertEqual(app.easy_at(), "cases")


class NothingIsLost(Way):
    def test_typed_text_survives_every_switch(self):
        app = self.app
        app.deiconify()
        app.go_to("bug")
        app.var_title.set("Mein Titel")
        app.txt_desc.insert("1.0", "Mein Text")
        here = lambda: (app.var_title.get(), app.txt_desc.get("1.0", "end").strip())
        steps = [lambda m=m: app.set_mode(m) for m in ("fortgeschritten", "anfaenger", "experte")] + [lambda r=r: app.set_role(r) for r in role.ROLES] + [lambda c=c: app.set_language(c) for c in ("fi", "en", "de")] + \
                [lambda k=k: app.go_to(k) for k in ("start", "cases", "log", "news", "bug", "rep")]
        for n, do in enumerate(steps):
            do()
            self.settle(.05)
            self.assertEqual(here(), ("Mein Titel", "Mein Text"), n)

    def test_typed_text_is_on_the_disk_before_anything_can_crash(self):
        app = self.app
        app.txt_desc.insert("1.0", "Noch nicht gespeichert")
        end = time.time() + 12
        while not list(app.CASES.glob("*.json")) and time.time() < end:
            self.settle(.1)
        f, = app.CASES.glob("*.json")
        self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["desc"], "Noch nicht gespeichert")

    def test_an_open_draft_stays_when_another_case_is_opened(self):
        app = self.app
        other = self.case(1)
        app.refresh_cases()
        app.txt_desc.insert("1.0", "Entwurf A")
        mine = app.case_id()
        app.open_case_file(app.CASES / f"{other}.json")
        self.assertEqual(json.loads((app.CASES / f"{mine}.json").read_text(encoding="utf-8"))["desc"], "Entwurf A")


class Uncomfortable(Way):
    def test_broken_cases_hide_nothing_else(self):
        app = self.app
        self.case(1)
        for n, text in enumerate(("", "{", "[]", "null", '{"title": 5, "desc": null}', '{"bugreport": 3}', "\x00\x01"), 2):
            (app.CASES / f"2026-12-0{n}_100000.json").write_text(text, encoding="utf-8")
        app.deiconify()
        app.refresh_cases()
        for page in app.areas.pages.values():
            app.main.select(page)
            self.settle(.05)
        self.assertIn("2026-12-01_100000", app.cases_page.tree.get_children())
        start.waiting(app), start.going_on(app)

    def test_many_cases(self):
        app = self.app
        app.CASES.mkdir(exist_ok=True)
        for n in range(1500):
            (app.CASES / f"2025-{n // 28 % 12 + 1:02}-{n % 28 + 1:02}_{100000 + n}.json").write_text(json.dumps({"title": f"Fall {n}", "desc": "x", "status": "gemeldet"}), encoding="utf-8")
        app.deiconify()
        app.refresh_cases()
        app.main.select(app.page_cases)
        self.settle()
        t = time.perf_counter()
        for page in (app.page_start, app.page_cases) * 3:
            app.main.select(page)
            app.update()
        self.assertEqual(len(app.cases_page.tree.get_children()), 1500)
        self.assertLess((time.perf_counter() - t) / 6, 1.5)                                 # Sekunden je Wechsel, auf einem langsamen Rechner

    def test_no_net_says_so_and_keeps_what_is_there(self):
        app = self.app
        self.case(1, link=REPORT, report=REPORT, sent=True)
        app.refresh_cases()
        self.question()

        def none(*a, **k):
            raise online.NotThere("Kein Netz")
        reposync.at_start(app, none)
        self.settle()
        self.assertEqual(app.repo.links[REPORT.lower()]["raw"], "question")

    def test_old_settings_start_and_nothing_gets_lost(self):
        """Einstellungen von 1.297 und 1.310 kennen die neuen Schlüssel nicht und umgekehrt."""
        app = self.app
        app.cfg |= {"tab_width": {"bug": 120}, "bug_column": [200, 180], "bug_fold": {"hints": True}, "etwas_von_frueher": [1, 2]}
        app.save_cfg()
        import gui
        again = gui.load_config()
        self.assertEqual((again["bug_column"], again["etwas_von_frueher"]), ([200, 180], [1, 2]))

    def test_the_smallest_window_cuts_off_no_main_button(self):
        """In jeder Form und im Design für wenig Sehkraft, auch mit einem langen Hinweis in der Zeile."""
        app, b = self.app, self.app.beginner
        app.set_mode("anfaenger")
        app.geometry("{}x{}".format(*app.minsize()))
        app.deiconify()
        app.show_easy("case")
        for theme in ("contrast", "starnight", "light"):
            for form in look.FORMS:
                app.set_theme(theme, form)
                app.var_info.set("Dieser Bericht ist noch nicht gemeldet. Trag den Link zu deinem Beitrag ein, oder melde ohne Discord nur ins Berichte-Repo.")
                self.settle(.2)
                right, low = app.winfo_rootx() + app.winfo_width(), app.winfo_rooty() + app.winfo_height()
                for w in (b.btn_back, b.btn_next, b.btn_discard, *b.nav.winfo_children()):
                    with self.subTest(theme=theme, form=form, w=str(w.cget("text"))):
                        self.assertTrue(w.winfo_viewable())
                        self.assertLessEqual(w.winfo_rootx() + w.winfo_width(), right)
                        self.assertLessEqual(w.winfo_rooty() + w.winfo_height(), low)
                        self.assertGreaterEqual(w.winfo_height(), w.winfo_reqheight())

    def test_every_language_opens_every_page(self):
        app = self.app
        app.deiconify()
        for code in lang.LANGS:
            app.set_language(code)
            for page in app.areas.pages.values():
                if str(app.main.tab(page, "state")) != "hidden":
                    app.main.select(page)
                    app.update()
            self.assertEqual(app.var_info.get().count("Programmfehler"), 0, code)
        app.set_language("de")

    def test_the_first_start_shows_no_level_nobody_chose(self):
        app = self.app
        app.cfg["choose_level"] = True
        app.set_mode("anfaenger")
        self.assertEqual(app.btn_role.cget("text"), f"👤 {role.ROLES[role.of(app.cfg)]}")
        app._first_choice("anfaenger")
        self.assertIn("Anfänger", app.btn_role.cget("text"))


class Everybody(Way):
    def test_every_role_at_every_level_opens_everything(self):
        app = self.app
        case = self.case(1)
        app.refresh_cases()
        before = (app.CASES / f"{case}.json").read_bytes()
        app.deiconify()
        for who in role.ROLES:
            for mode in ("anfaenger", "fortgeschritten", "experte"):
                with self.subTest(role=who, mode=mode):
                    app.set_role(who)
                    app.set_mode(mode)
                    for key in [k for k in app.areas.tabs() if app.areas.tab(k, "state") == "normal"]:
                        if mode != "anfaenger" and all(i.window for i in app.areas.inside(next(a for a in areas.AREAS if a.key == key))):
                            continue                                                    # hier gibt es nur Fenster, sie haben eigene Tests
                        app.areas.select(key)
                        self.settle(.05)
                        self.assertEqual(app.areas.select(), key)
                        for i in app.areas.inside(app.areas.now()) if mode != "anfaenger" else ():
                            if not i.window:
                                app.go_to(i.key)
                                app.update()
                                self.assertEqual(str(app.main.select()), app.areas.pages[i.key])
        self.assertEqual((app.CASES / f"{case}.json").read_bytes(), before)                 # vom Ansehen ändert sich kein Fall


class Language(Way):
    def test_the_first_start_speaks_the_language_of_windows(self):
        import gui
        with mock.patch.object(gui, "CONFIG_FILE", self.app.CASES.parent / "gibt_es_nicht.json"):
            for code in ("en", "fr"):
                with mock.patch.object(lang, "system", lambda code=code: code):
                    self.assertEqual(gui.load_config()["lang"], code)
        self.assertIn(lang.system(), lang.LANGS)

    def test_it_can_be_changed_on_the_very_first_page(self):
        app = self.app
        app.deiconify()
        app.cfg["choose_level"] = True
        app.set_mode("anfaenger")
        self.settle()
        self.assertTrue(app.cards.picker.winfo_ismapped())
        app.set_language("en")
        self.settle()
        self.assertEqual(app.cards.btns["anfaenger"].cget("text"), lang.tr("Hier anfangen"))
        self.assertNotEqual(lang.tr("Hier anfangen"), "Hier anfangen")
        app.set_language("de")


class Known(unittest.TestCase):
    def test_waiting_counts_each_case_once(self):
        c = cs.Case(id="a", title="t", status=cs.ASKS, link="", asked=True)
        self.assertEqual([len(x) for x in cs.waiting([c], {"a"})], [1, 0])


if __name__ == "__main__":
    unittest.main()
