"""Jeder wählt seine KI selbst (ais.py, aibutton.Pair, Einstellungen „KI“). Keine KI wird wirklich gefragt. Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import ais  # noqa: E402
import batch  # noqa: E402
import cases  # noqa: E402
import cloud  # noqa: E402
import costs  # noqa: E402
import english  # noqa: E402
import gui  # noqa: E402
from appcase import AppCase  # noqa: E402

CAUSE = "### Ursache\nZeile 1 in common/a.txt\n### Lösung\nx\n### Discord (English)\nx"


def app_with(**cfg):
    return SimpleNamespace(cfg=cfg, program_there=lambda e: False)


class Order(unittest.TestCase):
    def test_without_a_choice_all_is_as_ever(self):
        a = app_with()
        self.assertEqual((ais.order(a), ais.chain(a), ais.boss(a), ais.ranked(a)), (["ollama", "claude", "chatgpt", "gemini"], ["ollama", "claude"], "claude", False))
        self.assertEqual([ais.pick(a, e) for e in ("ollama", "claude")], ["ollama", "claude"])

    def test_own_order(self):
        a = app_with(ai_order=["gemini", "claude"])
        self.assertEqual((ais.order(a), ais.chain(a), ais.pick(a, "ollama"), ais.boss(a)), (["gemini", "claude", "ollama", "chatgpt"], ["gemini", "claude"], "gemini", "claude"))
        a = app_with(ai_order=["claude"], ai_use={"ollama": False})
        self.assertEqual((ais.order(a), ais.chain(a), ais.pick(a, "ollama"), ais.boss(a, "claude")), (["claude", "chatgpt", "gemini"], ["claude"], "claude", ""))

    def test_only_unticked(self):
        a = app_with(ai_use={"ollama": False})
        self.assertEqual((ais.pick(a, "ollama"), ais.pick(a, "claude"), ais.ranked(a)), ("claude", "claude", False))
        a = app_with(ai_use=dict.fromkeys(ais.table(), False))
        self.assertEqual((ais.order(a), ais.pick(a, "claude"), ais.boss(a)), ([], "", ""))

    def test_broken_settings_do_no_harm(self):
        for bad in ({"ai_use": 5, "ai_order": "x"}, {"ai_use": [], "ai_order": [3, None, "weg", "claude", "claude"]}):
            a = app_with(**bad)
            self.assertEqual(sorted(ais.order(a)), ["chatgpt", "claude", "gemini", "ollama"])
            self.assertTrue(ais.chain(a))

    def test_the_name_in_a_text(self):
        self.assertEqual(ais.say("☁  Mit Claude analysieren", "claude"), "☁  Mit Claude analysieren")
        self.assertEqual(ais.say("Claude Code wurde nicht gefunden. Claude fehlt.", "gemini"), "Gemini wurde nicht gefunden. Gemini fehlt.")

    def test_json_out_of_an_answer(self):
        self.assertEqual(english.read('Sure:\n```json\n{"text": "a {b}"}\n```'), {"text": "a {b}"})
        for bad in ("", "nichts", "{kaputt", "[1]"):
            self.assertEqual(english.read(bad), {})


class InTheTool(AppCase):
    """Alles einmal nur mit Claude, einmal nur mit Gemini, einmal nur lokal und einmal ohne KI."""

    def setUp(self):
        super().setUp()
        app = self.app
        app._engines, app._abilities, app.engines_known, app.ollama_runs = (["m"], True), {}, True, True
        app.cmb_model.set("m")
        for folder in self.mods.values():
            (Path(folder) / "common").mkdir()
            (Path(folder) / "common" / "a.txt").write_text("foo_bar_x = {\n\ta = 1\n}\n", encoding="utf-8")
        self.asked, self.reply = [], lambda who, prompt: "URTEIL: BESTÄTIGT" if "strenger, skeptischer Gutachter" in prompt else CAUSE
        say = lambda who: lambda prompt, *a, **k: self.answer(who, prompt)
        for target, name, value in ((app, "_run_ollama", say("ollama")), (app, "_run_claude", say("claude")), (app, "_run_cloud", lambda p, model, prompt, *a, **k: self.answer(p.id, prompt)),
                                    (app, "_ollama_gpu_share", lambda *a: None), (app, "_ollama_unload", lambda *a: None), (gui, "find_claude", lambda: ["claude"]), (cloud, "ready", lambda e: e in cloud.PROVIDERS),
                                    (gui, "stellaris_running", lambda: False), (costs, "allowed", lambda a, text, who="claude": self.paid.append(who) or True),
                                    (costs, "allowed_from_thread", lambda a, text, stopped, who="claude": self.paid.append(who) or True)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.paid = []

    def answer(self, who, prompt):
        self.asked.append(who)
        got = self.reply(who, prompt)
        if isinstance(got, Exception):
            raise got
        return got

    def choose(self, *order, off=()):
        self.app.cfg["ai_order"], self.app.cfg["ai_use"] = list(order), {e: False for e in off}
        self.app.ais_changed()
        self.app.update_idletasks()

    def wait(self):
        app, end = self.app, time.time() + 30

        def poll():
            app.after(10, poll) if app._busy and time.time() < end else app.quit()
        app.after(0, poll)
        app.mainloop()
        app.update()
        self.assertFalse(app._busy)

    WAYS = {"claude": ("ollama", "gemini"), "gemini": ("ollama", "claude"), "ollama": ("claude", "gemini")}

    def case(self):
        app = self.app
        app.new_case(keep=False)
        app.txt_desc.insert("1.0", "Der Name bei foo_bar_x ist falsch")
        app.start_bug_search()
        self.wait()

    def test_the_search_with_each_alone(self):
        app = self.app
        for one, off in self.WAYS.items():
            self.choose(one, off=off)
            self.case()
            self.asked.clear()
            self.assertEqual(app.btn_bug_local.needs, one)
            app.btn_bug_local.invoke()
            self.wait()
            self.assertEqual(set(self.asked), {one})
            self.assertIn("Zeile 1", app._last_bug_analysis, one)
            app.txt_ask.insert("1.0", "Und warum?")
            app.btn_ask.invoke()
            self.wait()
            self.assertEqual(set(self.asked), {one})
            app._set_text(app.txt_ask, "")

    def test_a_question_right_after_loading(self):
        """Noch keine Analyse in dieser Sitzung, und die KI sieht selbst nach."""
        app = self.app
        self.choose("gemini", off=("ollama", "claude"))
        self.case()
        self.assertEqual((app._looks, app._looked), ([], ""))
        app.txt_ask.insert("1.0", "Und warum?")
        app.btn_ask.invoke()
        self.wait()
        self.assertEqual((self.asked, self.dialogs), (["gemini"], []))

    def test_the_small_tasks_with_each_alone(self):
        app, r = self.app, self.app.report_page
        for one, off in self.WAYS.items():
            if one == "ollama":                                                 # der alte Weg, den prüfen die Tests zum Bugreport
                continue
            self.choose(one, off=off)
            self.case()
            r.vars["title"].set("Falscher Name")
            r._set(r.txt["problem"], "Der Name ist falsch")
            self.reply = lambda who, prompt: '{"title": "Wrong name", "problem": "The name is wrong"}'
            self.asked.clear()
            r.btn_tr.invoke()
            self.wait()
            self.assertEqual((self.asked, r.vars["title_en"].get(), r.txt["problem"].get("1.0", "end").strip()), ([one], "Wrong name", "The name is wrong"))
            self.reply = lambda who, prompt: CAUSE
            app.save_case()

    def test_the_fields_with_any_other(self):
        """Neben „Felder ins Englische“ steht jede andere KI, die eingerichtet und eingeschaltet ist."""
        app, r = self.app, self.app.report_page
        labels = lambda: r.more_tr.fill() or [r.more_tr.menu.entrycget(i, "label") for i in range((r.more_tr.menu.index("end") or 0) + 1)] if r.more_tr.rest() else []
        for order, off, rest in (((), (), ["claude", "gemini"]), (("gemini", "claude"), (), ["claude", "ollama"]), (("claude",), ("gemini",), ["ollama"]), ((), ("claude", "gemini"), [])):
            self.choose(*order, off=off)
            self.assertEqual((r.more_tr.rest(), bool(r.more_tr.winfo_manager())), (rest, bool(rest)), (order, off))
            self.assertEqual(len(labels()), len(rest))
        self.choose()
        self.case()
        r.vars["title"].set("Falscher Name")
        r._set(r.txt["problem"], "Der Name `foo_bar_x` ist falsch")
        self.reply = lambda who, prompt: '{"title": "Wrong name", "problem": "The name ⟦0⟧ is wrong"}'
        self.asked.clear()
        self.paid.clear()
        self.assertEqual(labels(), ["☁  Felder ins Englische (Claude)", "☁  Felder ins Englische (Gemini)"])
        r.more_tr.menu.invoke(1)
        self.wait()
        self.assertEqual((self.asked, self.paid, r.vars["title_en"].get(), r.txt["problem"].get("1.0", "end").strip()), (["gemini"], ["gemini"], "Wrong name", "The name `foo_bar_x` is wrong"))

    def test_nothing_local_is_left_to_see(self):
        app = self.app
        app.deiconify()
        app.show_step(2)
        app.set_option("ai_set_open", True)
        self.choose("claude", off=("ollama",))
        app.update()
        for w in (app.cmb_model, app.lbl_ollama, app.btn_bug_claude):
            self.assertFalse(w.winfo_ismapped(), w)
        self.assertNotIn("lokal", app.REVIEWERS)
        self.assertNotIn("automatisch", app.REVIEWERS)
        started = []
        with mock.patch.object(app, "_start_ollama", lambda: started.append(1)), mock.patch.object(gui, "ollama_models", lambda url: started.append(2) or []):
            app.refresh_engines()
            end = time.time() + 3
            while app._engines[0] and time.time() < end:
                app.update()
                time.sleep(.01)
        self.assertEqual(started, [])
        self.assertFalse(app.has_vision())
        app.cfg.pop("ai_use")
        app.cfg.pop("ai_order")
        app._engines = (["m"], True)
        app.ais_changed()
        app.update()
        self.assertTrue(app.cmb_model.winfo_ismapped() and app.lbl_ollama.winfo_ismapped())      # und wieder da, an derselben Stelle

    def test_every_ai_with_its_state_below(self):
        app = self.app
        app.deiconify()
        app._on_engines((["m"], True))
        app.update()
        said = app.badge_said
        self.assertTrue(all(b.cget("text")[0] in "●○" and len(b.cget("text")) > 5 for b in app.badges.values()))      # Zeichen und Name stehen immer da, nie nur eine Farbe
        self.assertIn("nicht verbunden", app.badge_tips["chatgpt"].text)
        self.assertEqual(said, {"ollama": "● Ollama bereit", "claude": "● Claude: bereit", "chatgpt": "○ ChatGPT: nicht verbunden", "gemini": "● Gemini: bereit"})
        self.assertEqual([str(app.badges[e].cget("foreground")) for e in ("chatgpt", "claude")], [app.pal["warn"], app.pal["ok"]])
        self.choose("claude", off=("ollama", "chatgpt"))
        app.update()
        self.assertEqual([e for e, b in app.badges.items() if b.winfo_ismapped()], ["gemini", "claude"])      # Abgewählte stehen nicht da

    def test_without_any_ai(self):
        app = self.app
        app.deiconify()
        self.choose(off=tuple(ais.table()))
        app.update()
        for b in app.ai_parts:
            self.assertFalse(b.winfo_ismapped(), b.cget("text"))
        self.assertEqual(app.ai_line(), "")
        self.case()                                                             # suchen geht weiter
        self.assertTrue(app._bug_ctx_text)
        self.assertEqual(self.asked, [])

    def test_the_next_checker_when_one_fails(self):
        app = self.app
        self.choose("claude", "gemini", "ollama")
        self.assertEqual((app.reviewer(), app.var_review.get()), ("Gemini", True))
        self.case()
        self.asked.clear()

        def reply(who, prompt):
            if "strenger, skeptischer Gutachter" in prompt:
                return cloud.Failed("weg") if who == "gemini" else "URTEIL: BESTÄTIGT"
            return CAUSE
        self.reply = reply
        app.btn_bug_local.invoke()
        self.wait()
        self.assertEqual(self.asked, ["claude", "gemini", "ollama"])
        self.assertEqual(app._ai_verdict, "BESTÄTIGT")

    def test_many_at_once(self):
        app, page = self.app, self.app.cases_page
        self.choose("claude", off=("ollama", "gemini"))
        ids = []
        for n in range(2):
            app.new_case()
            app.txt_desc.insert("1.0", f"Fehler {n} bei foo_bar_x")
            app.save_case()
            ids.append(app.case_id())
        app.new_case()
        page.fill()
        page.tree.selection_set(ids)
        questions = []
        with mock.patch.object(gui.casespage.messagebox, "askyesno", lambda *a, **k: questions.append(a[1]) or True):
            page.btn_many_local.invoke()
            end = time.time() + 30

            def poll():
                app.after(10, poll) if app.batch and time.time() < end else app.quit()
            app.after(0, poll)
            app.mainloop()
        self.assertEqual(set(self.asked), {"claude"})
        self.assertEqual(len(questions), 1)
        self.assertEqual(app.known.read(app.CASES / f"{ids[0]}.json").result, cases.SOLO)

    def test_who_a_row_may_ask(self):
        self.choose("gemini", "claude")
        for engine, review, want in (("ollama", "lokal", set()), ("ollama", "automatisch", {"claude"}), ("gemini", "Claude", {"gemini", "claude"}), ("claude", "", {"claude"})):
            b = SimpleNamespace(app=self.app, engine=engine, review=review, how={})
            self.assertEqual(batch.Batch._asked(b), want)

    def test_the_settings(self):
        app = self.app
        app.show_settings("ai")
        win = app._settings
        self.assertEqual([b.get() for b in win.roles], ["Lokale KI", "Claude", "–", "–"])
        win.roles[0].current(win.offers[0].index("claude"))
        win._role(0)
        self.assertEqual((app.cfg["ai_order"], app.btn_bug_local.needs), (["claude", "ollama"], "claude"))
        win.var_none.set(True)
        win.uses["ollama"].set(False)
        win._used()
        self.assertEqual((app.cfg["ai_order"], [b.get() for b in win.roles][:2], app.var_review.get()), (["claude"], ["Claude", "–"], False))
        win.roles[1].current(win.offers[1].index("gemini"))
        win._role(1)
        self.assertEqual((app.reviewer(), app.var_review.get()), ("Gemini", True))
        win.roles[1].current(win.offers[1].index(""))
        win._role(1)
        self.assertEqual(app.cfg["ai_order"], ["claude"])
        win.btn_usual.invoke()
        self.assertEqual((ais.ranked(app), app.btn_bug_local.needs, app.btn_bug_local.cget("text").strip()), (False, "ollama", "🖥  Lokal analysieren"))
        win.close()


if __name__ == "__main__":
    unittest.main()
