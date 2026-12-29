"""Reiter „Texte & Vorschau“ (textpage.py) mit Vorschlägen beim Tippen. Start: python -m unittest discover tests"""
import sys
import tempfile
import time
import tkinter as tk
import traceback
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import scanner  # noqa: E402
import textdrafts  # noqa: E402
import textpage  # noqa: E402
import textquick  # noqa: E402
from appcase import AppCase  # noqa: E402

EN = {"fleet_trace": "Trace Fleet Deployments", "fleet_other": "Fleet", "ship_a": "§YFleet§! of Ships", "only_en": "Quantum Torpedo", "same": "Warp Core Breach now"}
DE = {"fleet_trace": "Flottenbewegungen verfolgen", "fleet_other": "Flotte", "ship_a": "Flotte aus Schiffen", "same": "Warp Core Breach now"}


def write(root: Path):
    for lang, texts in (("english", EN), ("german", DE)):
        d = root / "localisation" / lang
        d.mkdir(parents=True, exist_ok=True)
        (d / f"a_l_{lang}.yml").write_text(f"l_{lang}:\n" + "".join(f' {k}:0 "{t}"\n' for k, t in texts.items()), encoding="utf-8-sig")
    (root / "events").mkdir(exist_ok=True)
    (root / "events" / "e.txt").write_text("country_event = {\n id = my.1\n title = fleet_trace\n}\n", encoding="utf-8")


class Fast(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        write(Path(tmp.name))
        self.root = Path(tmp.name)
        self.quick = textquick.Quick(scanner.build_loc_index(self.root, None))

    def test_beginning_first_then_containing(self):
        self.assertEqual(self.quick.find("fleet"), ["fleet_other", "fleet_trace", "ship_a"])
        self.assertEqual(self.quick.find("deploy"), ["fleet_trace"])
        self.assertEqual(self.quick.find("FLOTTENB"), ["fleet_trace"])          # deutsch, Groß und klein egal
        self.assertEqual(self.quick.find("fleet of"), ["ship_a"])               # Farbzeichen stören nicht
        self.assertEqual((self.quick.find("f"), self.quick.find("xyz"), len(self.quick.find("fleet", 2))), ([], [], 2))

    def test_did_you_mean(self):
        for typed, key in (("Trace Flet Deploiments", "fleet_trace"), ("Quantum Torpeto", "only_en"), ("flotenbewegungen verfolgen", "fleet_trace"), ("flet trace", "fleet_trace")):
            self.assertEqual(self.quick.like(typed)[0][0], key, typed)
        self.assertEqual(self.quick.like("ganz etwas anderes hier"), [])

    def test_fast_enough_while_typing(self):
        index = scanner.LocIndex()
        entry = lambda t: mock.Mock(text=t)
        index.entries = {"english": {f"key_{n}": entry(f"Some longer sample text number {n} for the tool") for n in range(30000)}, "german": {}}
        quick = textquick.Quick(index)
        began = time.process_time()
        quick.find("number 29999")
        self.assertLess(time.process_time() - began, 1)

    def test_drafts_survive_and_a_locked_file_is_tried_again(self):
        f = self.root / "staende" / "t.json"
        s = textdrafts.Store(f)
        self.assertTrue(s.put("a", {"german": "x"}))
        self.assertFalse(s.put("a", {"german": "xy"}))
        with mock.patch.object(Path, "replace", side_effect=PermissionError):
            s.save()
        self.assertTrue(s.dirty)
        s.save()
        self.assertEqual(textdrafts.Store(f).texts, {"a": {"german": "xy"}})
        self.assertTrue(s.put("a", {}))
        s.save()
        self.assertEqual(textdrafts.Store(f).texts, {})
        f.write_text("[kaputt", encoding="utf-8")
        self.assertEqual(textdrafts.Store(f).texts, {})


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.page = self.app.text_page
        write(Path(self.app.cfg["mod_root"]))
        p = mock.patch.object(self.page.box, "_left", lambda: None)             # auf dem Testrechner gehört die Tastatur oft einem anderen Programm
        p.start()
        self.addCleanup(p.stop)
        self.app.deiconify()
        self.app.main.select(self.app.page_text)
        self.app.update()

    def wait(self, done):
        closed, real = [], self.page.box.close                                  # wer die Liste geschlossen hat, falls es klemmt
        self.page.box.close = lambda: (self.page.box.win and closed.append("".join(traceback.format_stack(limit=6))), real())[1]
        end = time.monotonic() + 30
        while not done() and time.monotonic() < end:
            self.app.update()
            time.sleep(.01)
        self.page.box.close = real
        self.assertTrue(done(), closed)

    def search(self, text):
        self.page.search(text)
        self.wait(lambda: not self.app._busy)
        self.app.update()

    def type_(self, lang, text):
        t = self.page.txt[lang]
        t.delete("1.0", "end")
        t.insert("1.0", text)
        self.page._keep()

    def shown(self) -> str:
        return self.page.view.get("1.0", "end")

    FR = {"fleet_trace": "Suivre les déploiements", "fleet_other": "Flotte", "ship_a": "Flotte de vaisseaux", "same": "Warp Core Breach now"}
    RU = {"fleet_trace": "Отследить флот", "fleet_other": "Флот"}

    def more_languages(self, **texts):
        for lang, rows in texts.items():
            d = Path(self.app.cfg["mod_root"]) / "localisation" / lang
            d.mkdir(parents=True, exist_ok=True)
            (d / f"a_l_{lang}.yml").write_text(f"l_{lang}:\n" + "".join(f' {k}:0 "{t}"\n' for k, t in rows.items()), encoding="utf-8-sig")
        self.app._refresh_loc_langs()
        self.page._show_lang()

    def choose(self, lang):
        self.page.cmb_lang.current(self.app.loc_langs.index(lang))
        self.page._lang_chosen()
        self.wait(lambda: not self.app._busy)
        self.app.update()

    def test_beside_english_stands_any_language_of_the_mod(self):
        app, page = self.app, self.page
        self.more_languages(french=self.FR, russian=self.RU)
        self.search("fleet")
        self.type_("german", "Meine Flotte")
        for lang, texts, code in (("french", self.FR, "FR"), ("russian", self.RU, "RU")):
            self.search("fleet")
            self.choose(lang)
            self.assertEqual((page.lang, page.key, page._value(lang)), (lang, "fleet_other", texts["fleet_other"]))      # derselbe Eintrag, andere Sprache
            self.search(texts["fleet_trace"][:9])                                # auch die Suche kennt sie
            self.assertEqual((page.key, page._value(lang)), ("fleet_trace", texts["fleet_trace"]))
            self.assertIn(f"{code}  ", self.shown())
            page.var_prob.set(True)
            self.search("quantum")
            page.var_prob.set(False)
            self.assertEqual(page.tree.set(page.tree.selection()[0], "status"), f"{code} fehlt")
            self.type_(lang, f"Neu {code}")
            asked = []
            app._engines = (["m"], True)
            with mock.patch.object(app, "_run_ollama", lambda prompt, *a: asked.append(prompt) or f"Text {code}"), mock.patch.object(app, "_ollama_unload", lambda *a: None), mock.patch("gui.stellaris_running", lambda: False):
                page.translate()
                self.wait(lambda: not app._busy)
            self.assertEqual(page._value(lang), f"Text {code}")
            self.assertIn({"FR": "French", "RU": "Russian"}[code], asked[0])
            self.assertNotIn("Flotte\"", asked[0].split("Englisch:")[0] if code == "RU" else "")      # keine deutschen Beispiele
        self.choose("german")
        self.search("fleet")
        self.assertEqual(page._value("german"), "Meine Flotte")                 # Angefangenes ist noch da
        self.assertEqual(page.drafts.texts["only_en"], {"french": "Text FR", "russian": "Text RU"})      # und die anderen Sprachen auch

    def test_collected_and_reported_in_the_chosen_language(self):
        app, page = self.app, self.page
        self.more_languages(french=self.FR)
        self.choose("french")
        self.search("fleet")
        self.type_("french", "Flottes")
        with mock.patch("textpage.messagebox.askyesno", return_value=True), mock.patch.object(app.testmod_page, "_ensure", lambda: page.tm.setup() or True):
            page.save()
        self.assertEqual(page.tm.loc_entries(), {"fleet_other": {"french": "Flottes"}})
        self.assertIn("FR: Flottes", page.lst.get(0))
        self.assertIn("Französisch", app.testmod_page.lbl_lang.cget("text"))
        app.testmod_page.var_key.set("fleet_trace")
        app.testmod_page.load_loc()
        self.assertEqual(app.testmod_page.var_de.get(), self.FR["fleet_trace"])
        page.to_report()
        r = app.report_page
        self.assertEqual(r.vars["what_where"].get(), "localisation/french")
        self.assertIn("a_l_french.yml", r.txt["problem"].get("1.0", "end"))
        self.assertIn('fleet_other:0 "Flottes"', r.txt["fix"].get("1.0", "end"))

    def test_which_language_comes_first(self):
        pick = textpage.loclang.pick
        self.assertEqual([pick(c, there, own) for c, there, own in (({}, ["german", "french"], "fr"), ({}, ["german", "french"], "fi"), ({"texts_lang": "russian"}, ["german", "russian"], "fr"), ({"texts_lang": "weg"}, ["german"], "de"), ({}, ["polish"], "de"), ({}, [], "de"))],
                         ["french", "german", "russian", "german", "polish", "german"])
        with mock.patch.object(textpage, "current_language", lambda: "fi"):
            self.page._welcome()
        self.assertIn("In deiner Sprache hat die Mod keine Texte", self.shown())

    def test_help_until_something_is_chosen(self):
        self.assertIn("In die Sammlung", self.shown())
        with mock.patch.object(self.page, "search") as go:
            at = self.page.view.search("Trace Fleet", "1.0")
            tag = next(t for t in self.page.view.tag_names(at) if t.startswith("go_"))
            self.assertTrue(self.page.view.tag_bind(tag, "<Button-1>", None))
            self.assertIn("link", self.page.view.tag_names(at))
        self.assertFalse(go.called)

    def test_typed_text_is_never_lost(self):
        page = self.page
        self.search("fleet")
        self.assertEqual(page.key, "fleet_other")
        self.type_("german", "Meine Flotte")
        row = page.tree.selection()[0]
        self.assertTrue(page.tree.set(row, "key").startswith("✎ "))
        page.tree.selection_set("1")                                            # anderer Treffer
        self.app.update()
        self.assertEqual((page.key, page._value("german")), ("ship_a", DE["ship_a"]))
        self.search("quantum")                                                  # neue Suche
        self.search("fleet")
        self.assertEqual((page.key, page._value("german")), ("fleet_other", "Meine Flotte"))
        self.assertIn("angefangen", page.var_head.get())
        self.assertEqual(textdrafts.Store(page.drafts.file).texts, {"fleet_other": {"german": "Meine Flotte"}})      # auch nach einem Neustart
        page.reset()
        self.assertEqual((page.drafts.texts, page.tree.set(page.tree.selection()[0], "key")), ({}, "fleet_other"))

    def test_collecting_ends_the_draft_and_taking_out_brings_it_back(self):
        page, kept = self.page, {}
        tm = mock.Mock(exists=True, loc_entries=lambda: kept, set_loc=lambda k, t, case="": kept.update({k: t}), remove_loc=lambda k: kept.pop(k), meta=lambda *a: {"case": page._case()}, result=lambda *a: "")
        with mock.patch.object(type(page), "tm", tm), mock.patch.object(self.app.testmod_page, "_ensure", lambda: True):
            self.search("fleet")
            self.type_("german", "Meine Flotte")
            page.save()
            self.assertEqual((kept, page.drafts.texts), ({"fleet_other": {"german": "Meine Flotte"}}, {}))
            page.lst.selection_set(0)
            with mock.patch("textpage.messagebox.askyesno", return_value=True):
                page.remove()
            self.assertEqual(page.drafts.texts, {"fleet_other": {"german": "Meine Flotte"}})

    def test_suggestions_while_typing(self):
        page, box = self.page, self.page.box
        page.ent.focus_force()
        page.var_q.set("fleet")
        box.ask()
        self.wait(lambda: page.quick and box.win and "fleet_other" in box.ids)      # erst die Meldung, dann die Vorschläge
        self.assertEqual(box.ids[:2], ["fleet_other", "fleet_trace"])
        self.assertNotIn(self.app.focus_get_safe(), (box.win, box.tree))        # der Zeiger bleibt im Feld
        with mock.patch.object(page, "search") as go:
            self.assertIsNone(box._enter(None))                                 # ohne Auswahl sucht Enter wie bisher
            self.assertFalse(go.called or box.win)
            box.ask()
            self.wait(lambda: box.win)
            box._step(1)
            box._step(1)
            self.assertEqual(box._enter(None), "break")
            self.assertEqual(go.call_args, mock.call("fleet_trace", exact=True))
        box.ask()
        self.wait(lambda: box.win)
        self.assertEqual((box._escape(None), box.win, page.var_q.get()), ("break", None, "fleet"))
        self.assertIsNone(box._escape(None))

    def test_list_closes_when_the_field_is_left(self):
        page, box = self.page, self.page.box
        left = type(box)._left
        for now, stays in ((page.ent, True), (self.app.main, False), (None, False)):
            box.show([("a", "a", "", "")])
            self.assertTrue(box.win)
            with mock.patch.object(self.app, "focus_get_safe", lambda now=now: now):
                left(box)
            self.assertEqual(bool(box.win), stays)
        box.show([("a", "a", "", "")])
        with mock.patch.object(self.app, "focus_get_safe", lambda: box.tree), mock.patch.object(page.ent, "focus_force") as back:
            left(box)
        self.assertTrue(box.win and back.called)
        box.close()

    def test_only_the_newest_question_counts(self):
        page, box = self.page, self.page.box
        page.ent.focus_force()
        asked = []

        def slow(text):
            asked.append(text)
            time.sleep(.1)
            return [(text, text, "", "")]
        box.find = slow
        for text in ("aa", "aab", "aabc"):
            page.var_q.set(text)
            box.ask()
        self.wait(lambda: box.win)
        self.assertEqual((asked, box.ids), (["aa", "aabc"], ["aabc"]))
        box.close()

    def test_empty_field_shows_what_was_looked_at(self):
        page, box = self.page, self.page.box
        self.search("fleet")
        page.tree.selection_set("1")
        self.app.update()
        page.ent.focus_force()
        page.var_q.set("")
        box.ask()
        self.assertEqual(box.ids[:2], ["ship_a", "fleet_other"])
        box._take(str(len(box.ids) - 1))                                        # „Liste leeren“
        self.assertEqual(self.app.cfg["texte_recent"], [])
        box.ask()
        self.assertIsNone(box.win)

    def test_nothing_found_offers_similar(self):
        self.search("Trace Flet Deploiments")
        self.assertIn("Meintest du", self.shown())
        self.assertIn("fleet_trace", self.shown())
        self.assertEqual(self.page.key, "")

    def test_all_missing_with_an_empty_field(self):
        self.page.var_prob.set(True)
        self.search("")
        self.assertEqual([r[1] for r in self.page._res if r[1] in EN], ["only_en", "same"])
        self.page.var_prob.set(False)
        self.page.search("")
        self.assertIn("mindestens zwei Zeichen", str(self.dialogs[-1]))

    def test_menu_and_place(self):
        app, page = self.app, self.page
        self.search("trace")
        m = tk.Menu(app, tearoff=False)
        page._menu(m, "0")
        with mock.patch.object(app, "copy_str") as copied:
            m.invoke(0)
            m.invoke(1)
        self.assertEqual([c.args[0] for c in copied.call_args_list], ["fleet_trace", DE["fleet_trace"]])
        m.invoke(3)
        self.assertIn("fleet_trace", app.var_terms.get())
        self.assertIn("events/e.txt : 3", self.shown())
        app.show_place("events/e.txt", 3, "fleet_trace")
        self.assertEqual(app.main.select(), str(app.page_bug))
        self.assertIn("title = fleet_trace", app.txt_bug_ctx.get("1.0", "end"))


if __name__ == "__main__":
    unittest.main()
