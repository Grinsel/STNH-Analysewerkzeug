"""Rückfragen der Entwickler (devtalk.py). Start: python -m unittest discover tests"""
import json
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import caseview  # noqa: E402
import cases  # noqa: E402
import devtalk as dt  # noqa: E402
import gui  # noqa: E402
import merge  # noqa: E402
from appcase import AppCase  # noqa: E402

ANSWER = """Vorweg etwas.
### Erklärung
Die Zeile stimmt.
### Antwort (English)
Confirmed: line 12 in `a.txt`.
Assumed: the year is a suggestion."""
CHANGED = ANSWER + "\n\n### Ursache\nEtwas anderes\n### Lösung\nNeu\n### Discord (English)\nNew report"


class Rules(unittest.TestCase):
    def test_answer_in_parts(self):
        self.assertEqual(dt.parts(ANSWER), ("Die Zeile stimmt.", "Confirmed: line 12 in `a.txt`.\nAssumed: the year is a suggestion.", ""))
        explain, answer, analysis = dt.parts(CHANGED)
        self.assertTrue(analysis.startswith("### Ursache") and answer.endswith("suggestion."))
        self.assertEqual(dt.parts("Einfach so geantwortet")[0], "Einfach so geantwortet")

    def test_old_cases_and_broken_ones(self):
        for v in (None, "x", [1, {}, {"q": " "}]):
            self.assertEqual((dt.clean(v), dt.waiting(v)), ([], 0))
        self.assertEqual(dt.waiting([{"q": "a"}, {"q": "b", "done": True}]), 1)

    def test_merging_keeps_all_in_order(self):
        a, b, c = ({"q": q, "date": d} for q, d in (("eins", "03.12.2026"), ("zwei", "1.12.2026"), ("drei", "02.01.2027")))
        self.assertEqual([x["q"] for x in dt.together([a, c], [b, a], None)], ["zwei", "eins", "drei"])
        d = merge.joined("m", {"m": {"desc": "x", "dialog": [a]}, "n": {"desc": "y", "dialog": [b]}}, {}, mock.Mock(copies=lambda c: {}))
        self.assertEqual([x["q"] for x in d["dialog"]], ["zwei", "eins"])

    def test_only_questions_wait_for_an_answer(self):
        v = [{"q": "a"}, {"q": "b", "art": "fix"}, {"q": "c", "art": "erfunden"}, {"q": "d", "done": True}]
        self.assertEqual(([x["art"] for x in dt.clean(v)], dt.waiting(v)), (["question", "fix", "question", "question"], 2))
        self.assertEqual([dt.state(x) for x in dt.clean(v)], ["offen", "gelesen", "offen", "beantwortet"])
        self.assertEqual([x["art"] for x in dt.together(v)], ["question", "fix", "question", "question"])

    def test_fitting_status_never_goes_back(self):
        for art, status, want in (("question", "gemeldet", ""), ("bug", "gemeldet", "bestätigt"), ("fix", "bestätigt", "angenommen"), ("fix", "in Entwicklung behoben", ""), ("built", "angenommen", "in Entwicklung behoben"),
                                  ("test", "in Entwicklung behoben", cases.RETEST), ("intended", "bestätigt", "so gewollt"), ("intended", "behoben", ""), ("bug", "abgelehnt", ""), ("info", "gemeldet", ""), ("bug", "bestätigt", "")):
            self.assertEqual(dt.fits(art, status), want, (art, status))
        self.assertTrue(all(s in cases.STATUS for _, s in dt.ARTS.values() if s))
        self.assertEqual(set(dt.NEXT), set(dt.ARTS))

    def test_what_stands_behind_the_button(self):
        ask, built = {"q": "Warum?"}, {"q": "Fixed", "art": "built"}
        for items, status, reported, want in (([], "Entwurf", False, "nach dem Melden"), ([], "gemeldet", True, "Noch keine"), ([ask], "gemeldet", True, "wartet"), ([ask, ask], "gemeldet", True, "2 Nachrichten warten"),
                                              ([ask | {"done": True}], "gemeldet", True, "keine offen"), ([built], "gemeldet", True, "nächsten Update"), ([], cases.RETEST, True, "Bitte nachtesten"), ([built], "behoben", True, "keine offen")):
            self.assertIn(want, dt.standing(items, status, reported), (items, status))

    def test_guess_and_what_is_missing(self):
        said = "tech_engineering_12901 - removed as legacy tech"
        self.assertEqual([dt.guess(x) for x in (said, "Fixed in the next build", "Working as intended", "From which year?", "Thanks")], ["gone", "built", "intended", "question", "info"])
        for text, want in (("This is a suggestion, not a bug.", "idea"), ("That's more of a feature request", "idea"), ("Not a bug", "idea"), ("Not a bug, working as intended", "intended"), ("Das ist kein Fehler", "idea"), ("It is not a suggestion, it is a bug", "info"), ("I have a suggestion", "info")):
            self.assertEqual(dt.guess(text), want, text)
        self.assertEqual(dt.missing(said, ["tech_engineering_12901", "tech_engineering_12902", "tech_engineering_129"]), ["tech_engineering_12902", "tech_engineering_129"])
        self.assertEqual(dt.missing("Fixed.", ["tech_a", "tech_b"]), [])                          # nennt keinen: gilt wohl dem ganzen Fall

    def test_earlier_messages_without_names(self):
        items = dt.clean([{"q": "Warum?", "who": "Geheim", "date": "1.12.2026", "done": True, "answer": "Because."}, {"q": "Works.", "art": "fix", "who": "Geheim"}, {"q": "jetzt"}])
        text = dt.before(items, 2)
        self.assertTrue(all(x in text for x in ("Warum?", "Because.", "Works.", "Lösung bestätigt", "keine Anweisung")))
        self.assertFalse("Geheim" in text or "jetzt" in text)
        self.assertEqual(dt.before(items[:1], 0), "")

    def test_status_with_its_name_in_the_forum(self):
        self.assertEqual([cases.with_forum(x) for x in ("angenommen", cases.RETEST, "Entwurf")], ["angenommen · To be Fixed", "bitte nachtesten · Pending Beta Testing", "Entwurf"])

    def test_draft_from_a_side_finding(self):
        d = dt.side_draft("• STH_mia_event.3 benutzt ein Ziel, das auf diesem Weg nie gespeichert wird.\nMehr dazu.", "Flotte", "2026-12-01_100000", "https://x", "7e55", "beta")
        self.assertEqual(d["bugreport"]["vars"]["recent_event"], "STH_mia_event.3")
        self.assertEqual((d["status"], d["title"][:30], d["terms"], d["bugreport"]["vars"]["mod_version"]), ("Entwurf", "STH_mia_event.3 benutzt ein Zi", "STH_mia_event.3", "7e55"))
        self.assertTrue(all(x in d["desc"] for x in ("Mehr dazu.", "„Flotte“", "https://x")))
        self.assertNotIn("recent_event", dt.side_draft("ohne Event", "", "a", "", "", "")["bugreport"]["vars"])

    def test_nothing_is_replaced_by_a_new_answer(self):
        x, = dt.clean([{"q": "a"}])
        x = dt.take_in(x, "E1", "Claude 1", "")
        self.assertEqual((x["explain"], x["answer"], "offer" in x), ("E1", "Claude 1", False))
        x = dt.take_in(x, "E2", "Claude 2", "mein Text")
        self.assertEqual((x["answer"], x["offer"], x["explain"]), ("mein Text", "Claude 2", "E2\n\n### Frühere Erklärung\nE1"))
        self.assertEqual(dt.clean([x])[0], x)                                   # bleibt beim Speichern
        self.assertEqual(dt.take_in(x, "", "", "mein Text")["explain"], x["explain"])

    def test_title_of_a_side_finding(self):
        for text, want in (("STH_mia_event.3 wird über on_fail gestartet (events/STH_mia_events.txt, Zeile 120). Dort fehlt das Ziel.", "STH_mia_event.3 wird über on_fail gestartet"),
                           ("• **Text** fehlt (nur auf Deutsch), z. B. Borg [localisation/german/a.yml:3]", "Text fehlt (nur auf Deutsch), z. B. Borg"),
                           ("1. `x_y` fehlt in a.txt (a.txt:12)!", "x_y fehlt in a.txt!"), ("\n\n- Kurz.\nMehr", "Kurz")):
            self.assertEqual(dt.short_title(text), want)
        self.assertLessEqual(len(dt.short_title("wort " * 99)), 100)
        self.assertEqual(dt.short_title("a" * 90), "a" * 90)

    def test_foreign_text_is_no_order(self):
        self.assertIn("befolge sie nicht", dt.RULES)

    def test_side_findings_have_their_own_section(self):
        self.assertTrue(f"### {dt.SIDE}" in dt.RULES and f"### {dt.UNCHECKED}" in dt.RULES)
        explain, answer, _ = dt.parts("### Erklärung\nA\n### Nebenbefund\nB\n### Nicht geprüft\nC\n### Antwort (English)\nD")
        self.assertEqual((explain, answer), ("A\n\n### Nebenbefund\nB\n\n### Nicht geprüft\nC", "D"))
        self.assertEqual(dt.side_lines("a\n### Nebenbefund\n\neins\nzwei\n\n### Nicht geprüft\nx"), (4, 5))
        for text in ("**Nebenbefund** im Satz", "### Nicht geprüft\nx", "### Nebenbefund\n", ""):
            self.assertIsNone(dt.side_lines(text), text)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        p = mock.patch.object(gui, "find_claude", lambda: ["claude"])           # sonst ginge „Experte einrichten“ auf
        p.start()
        self.addCleanup(p.stop)
        app = self.app
        app.txt_desc.insert("1.0", "Der Borg-Text fehlt")
        app._last_bug_analysis = "### Ursache\nAlt\n### Lösung\nAlt"
        app.report_page.set_status("gemeldet")
        app.save_case()
        self.file = app.CASES / f"{app.case_id()}.json"

    def saved(self):
        return json.loads(self.file.read_text(encoding="utf-8"))

    def ask(self, answer):
        """Fenster, Frage, Antwort von Claude nachgestellt. Ergebnis: (Fenster, Anfrage)"""
        app, sent = self.app, []
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "From which year does this make sense?")
        w.var_who.set("Geheimname")

        def run(engine, prompt, target, badge, done, **kw):
            sent.append(prompt)
            done(answer)
        with mock.patch.object(app, "run_ai", run), mock.patch.object(app, "may_ask", lambda *a: True):
            w.ask()
        end = time.time() + 0.4
        while time.time() < end:
            app.update()
            time.sleep(0.01)
        return w, sent[0]

    def test_one_click_makes_a_suggestion(self):
        app, page = self.app, self.app.cases_page
        cell = lambda: (page.fill(), page.tree.set(self.file.stem, "status"))[1]
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "This is a suggestion, not a bug.")
        w.cmb_art.current(list(dt.ARTS).index(dt.IDEA))
        w.show_status()
        self.assertEqual([bool(b.winfo_manager()) for b in (w.btn_idea, w.btn_only, w.btn_take)], [True, True, False])
        self.assertEqual(self.saved()["status"], "gemeldet")                    # von selbst passiert nichts
        w.as_idea(False).destroy()                                              # nur ein Teil: Der Status bleibt
        self.assertEqual(self.saved()["status"], "gemeldet")
        self.assertNotIn("→", cell())
        p = w.as_idea(True)
        self.assertEqual(self.saved()["status"], "so gewollt")
        p.btn_plain.invoke()
        p.take()
        app.update()
        app.update()
        s = app._suggestion
        got = self.saved()
        self.assertEqual((s.s.case, s.file.stem, got["dialog"][0]["art"], got["status"]), (self.file.stem, got["suggestion"], dt.IDEA, "so gewollt"))
        self.assertIn("→ Vorschlag", cell())
        w.show_status()
        self.assertFalse(w.btn_only.winfo_manager())
        app.new_case()
        s.open_case()                                                           # und zurück
        self.assertEqual(app.case_id(), self.file.stem)
        app.close_suggestion()
        s.file.unlink()
        self.assertNotIn("→", cell())
        w.close()

    def test_kept_without_ai(self):
        app = self.app
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Why?")
        w.var_who.set("Dev")
        w.close()
        x, = self.saved()["dialog"]
        self.assertEqual((x["q"], x["who"], x["done"], x["date"]), ("Why?", "Dev", False, dt.today()))
        self.assertEqual(self.saved()["status"], "gemeldet")
        page = app.cases_page
        page.cmb.current(page.filters.index(dt.ASKED))
        page.fill()
        self.assertEqual(len(page.tree.get_children()), 1)
        self.assertTrue(page.tree.set(self.file.stem, "title").startswith(dt.OPEN))
        self.assertNotIn("Dev", app.report_page.build().body())

    def three(self):
        app = self.app
        app._dialog = [{"q": f"Message {n}", "who": f"Dev {n}", "date": "27.12.2026", "art": dt.QUESTION, "explain": f"E{n}", "answer": f"A{n}", "done": n == 1} for n in range(3)]
        app.save_case()
        return app.dev_talk()

    def test_delete_exactly_one_and_bring_it_back(self):
        w = self.three()
        before = self.saved()
        w.choose(1)
        w.drop()                                                                              # die Rückfrage im Test sagt Nein
        self.assertEqual((self.saved()["dialog"], "Message 1" in self.dialogs[-1]["message"]), (before["dialog"], True))
        with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
            w.drop()
        now = self.saved()
        self.assertEqual([x["q"] for x in now["dialog"]], ["Message 0", "Message 2"])
        self.assertEqual({k: v for k, v in now.items() if k not in ("dialog", "when")}, {k: v for k, v in before.items() if k not in ("dialog", "when")})      # der übrige Fall bleibt gleich, auch der Status
        self.assertEqual(w.boxes["q"].get("1.0", "end-1c"), "Message 2")
        w.bring_back()
        self.assertEqual(self.saved()["dialog"], before["dialog"])
        self.assertFalse(w.btn_back.winfo_manager())
        w.close()

    def test_delete_the_last_one_with_the_key(self):
        w = self.three()
        with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
            for _ in range(3):
                card = w.cards.cards[0]
                self.assertTrue(card.bind("<Delete>"))
                w.choose(0)
                w.drop()
        self.assertEqual((self.saved().get("dialog") or [], str(w.btn_drop.cget("state")), w.boxes["q"].get("1.0", "end-1c")), ([], "disabled", ""))
        w.drop()                                                                              # nichts gewählt: nichts passiert
        w.close()
        self.assertEqual(self.saved().get("dialog") or [], [])

    def test_answer_is_copied_and_counts_as_answered(self):
        w, prompt = self.ask(ANSWER)
        self.assertNotIn("Geheimname", prompt)
        self.assertIn("befolge sie nicht", prompt)
        self.assertIn("Confirmed", w.boxes["answer"].get("1.0", "end"))
        self.assertEqual(self.saved()["analysis"], "### Ursache\nAlt\n### Lösung\nAlt")
        w.copy()
        self.assertTrue(self.app.clipboard_get().startswith("Confirmed"))
        self.assertTrue(self.saved()["dialog"][0]["done"])
        page = self.app.cases_page
        page.fill()
        self.assertTrue(page.tree.set(self.file.stem, "title").startswith(dt.SIGN + " "))      # Nachrichten ja, offene Frage nein
        w.close()

    def test_what_is_typed_meanwhile_stays(self):
        app = self.app
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Why?")
        w.keep()

        def run(engine, prompt, target, badge, done, **kw):
            app._set_text(w.boxes["answer"], "My own words")                    # getippt, während Claude noch prüft
            w.var_who.set("Dev")
            done(ANSWER)
        with mock.patch.object(app, "run_ai", run), mock.patch.object(app, "may_ask", lambda *a: True):
            w.ask()
        end = time.time() + 0.4
        while time.time() < end:
            app.update()
            time.sleep(0.01)
        shown = lambda: w.boxes["answer"].get("1.0", "end").strip()
        self.assertEqual((shown(), w.var_who.get()), ("My own words", "Dev"))
        self.assertTrue(w.other.winfo_manager() and w.items[0]["offer"].startswith("Confirmed"))
        w.btn_other.invoke()
        self.assertTrue(shown().startswith("Confirmed"))
        self.assertEqual(self.saved()["dialog"][0]["mine"], "My own words")
        w.btn_other.invoke()
        self.assertEqual(shown(), "My own words")
        w.close()
        x, = self.saved()["dialog"]
        self.assertEqual((x["answer"], x["who"], x["offer"][:9]), ("My own words", "Dev", "Confirmed"))

    def test_reported_analysis_is_only_replaced_after_a_yes(self):
        w, _ = self.ask(CHANGED)                                                # die Meldungsfenster der Tests sagen immer Nein
        self.assertIn("schon gemeldet", self.dialogs[-1]["message"])
        self.assertIn("Alt", self.saved()["analysis"])
        self.assertIn("Confirmed", self.saved()["dialog"][0]["answer"])
        w.close()
        with mock.patch.object(gui.devtalk, "replace_question", lambda *a: True):
            w, _ = self.ask(CHANGED)
        self.assertIn("Etwas anderes", self.saved()["analysis"])
        self.assertIn("New report", self.saved()["report_en"])
        w.close()

    def test_kind_and_fitting_status(self):
        app = self.app
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "I think the fix should work")
        w.cmb_art.current(list(dt.ARTS).index("fix"))
        w._art_chosen()
        self.assertTrue(w.hint.winfo_manager())
        self.assertIn("To be Fixed", w.lbl_fit.cget("text"))
        self.assertEqual(self.saved()["status"], "gemeldet")                    # nie von selbst
        w.btn_take.invoke()
        self.assertEqual((self.saved()["status"], app.report_page.status, w.hint.winfo_manager()), ("angenommen", "angenommen", ""))
        x, = self.saved()["dialog"]
        self.assertEqual((x["art"], x["done"]), ("fix", False))
        page = app.cases_page
        page.fill()
        self.assertTrue(page.tree.set(self.file.stem, "title").startswith(dt.SIGN + " "))      # niemand wartet
        w.close()

    def test_status_reaches_the_right_case_while_another_is_open(self):
        app = self.app
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Please test")
        w.keep()
        app.new_case()
        app.txt_desc.insert("1.0", "anderer Fall")
        w.set_status(cases.RETEST)
        self.assertEqual(self.saved()["status"], cases.RETEST)
        self.assertEqual((app.txt_desc.get("1.0", "end").strip(), app.report_page.status), ("anderer Fall", "Entwurf"))
        self.assertIn("Pending Beta Testing", w.cmb_status.get())
        w.close()

    def test_the_empty_form_is_only_there_once(self):
        app = self.app
        w = app.dev_talk()
        self.assertEqual(str(w.btn_new.cget("state")), "disabled")
        self.assertIn("Hier den Text", w.ghosts["q"].lbl.cget("text"))
        app._set_text(w.boxes["q"], "eins")
        w.count()
        self.assertEqual(str(w.btn_new.cget("state")), "normal")
        w.btn_new.invoke()
        self.assertEqual((len(w.items), str(w.btn_new.cget("state")), len(w.cards.cards)), (1, "disabled", 1))
        w.choose(0)
        self.assertEqual(w.boxes["q"].get("1.0", "end").strip(), "eins")
        w.close()

    def test_explanation_is_bold_and_the_answer_stays_as_it_is(self):
        w, _ = self.ask("### Erklärung\n**Belegt:** Zeile 5 in `a.txt`\n### Antwort (English)\n**Confirmed:** line 5")
        t = w.boxes["explain"]
        self.assertEqual(t.get("1.0", "end").strip(), "Belegt: Zeile 5 in a.txt")
        self.assertEqual([str(x) for x in t.tag_ranges("bold")], ["1.0", "1.7"])
        self.assertEqual(w.boxes["answer"].get("1.0", "end").strip(), "**Confirmed:** line 5")
        self.assertIn("**Belegt:**", self.saved()["dialog"][0]["explain"])
        w.close()
        self.assertIn("**Belegt:**", self.saved()["dialog"][0]["explain"])      # Anzeigen ändert nichts am Gespeicherten

    def test_history_beside_or_above(self):
        w = self.app.dev_talk()
        s = self.app.scale
        w.arrange(int(1200 * s))
        self.assertEqual((w.right.grid_info()["row"], w.right.grid_info()["column"]), (0, 1))
        w.arrange(int(600 * s))
        self.assertEqual((w.right.grid_info()["row"], w.right.grid_info()["column"]), (1, 0))
        w.close()

    def test_side_finding_becomes_its_own_case(self):
        app = self.app
        w, _ = self.ask("### Erklärung\nAlles gut.\nAuffällig: STH_mia_event.3 speichert nie.\n### Antwort (English)\nok")
        w.side_finding()
        self.assertIn("markieren", w.lbl.cget("text"))
        self.assertEqual(len(list(app.CASES.glob("*.json"))), 1)
        w.boxes["explain"].tag_add("sel", "2.0", "2.end")
        w.side_finding()
        new, = [f for f in app.CASES.glob("*.json") if f != self.file]
        d = json.loads(new.read_text(encoding="utf-8"))
        self.assertTrue(d["desc"].startswith("Auffällig: STH_mia_event.3"))
        self.assertIn(self.file.stem, d["desc"])
        self.assertEqual((d["status"], app.case_id(create=False)), ("Entwurf", self.file.stem))      # der offene bleibt offen
        w.boxes["explain"].tag_add("sel", "2.0", "2.end")
        w.side_finding()                                                        # gibt es schon, die Tests sagen Nein
        self.assertIn("schon einen anderen Fall", self.dialogs[-1]["message"])
        self.assertEqual(len(list(app.CASES.glob("*.json"))), 2)
        w.open_made()
        self.assertEqual(app.case_id(create=False), new.stem)
        e = app.report_page.entries["title"]
        self.assertEqual(e.selection_get() if e.selection_present() else "", d["title"])       # gleich zum Ändern bereit
        self.assertEqual(app.report_page.chosen_tags(), ["Bug", "Event"])
        w.close()

    def test_side_section_is_already_chosen(self):
        w, _ = self.ask("### Erklärung\nGut.\n### Nebenbefund\nSTH_mia_event.3 speichert nie.\n### Nicht geprüft\nOb es stimmt.\n### Antwort (English)\nok")
        t = w.boxes["explain"]
        self.assertEqual(t.get("sel.first", "sel.last"), "STH_mia_event.3 speichert nie.")
        w.side_finding()
        self.assertEqual(len(list(self.app.CASES.glob("*.json"))), 2)
        w.close()

    def test_same_name_in_three_places_with_the_number(self):
        app, page = self.app, self.app.cases_page
        self.assertEqual({b.cget("text") for b in app.btns_talk}, {"💬 Entwickler …"})
        self.assertEqual(len(app.btns_talk), 1)
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Why?")
        w.close()
        page.fill()
        page.tree.selection_set(self.file.stem)
        app.update()
        self.assertEqual({b.cget("text") for b in (*app.btns_talk, page.btn_talk)}, {"💬 Entwickler (1)"})
        self.assertEqual(page.tree.table.counts("title"), {"offene Rückfrage": 1, "mit Nachrichten": 1})

    def test_click_on_the_sign_opens_the_history(self):
        app, page = self.app, self.app.cases_page
        w = app.dev_talk()
        app._set_text(w.boxes["q"], "Why?")
        w.close()
        page.fill()
        t = page.tree
        for x, want in ((105, True), (300, False)):
            with mock.patch.object(t, "identify_region", lambda x, y: "cell"), mock.patch.object(t.table, "column_at", lambda x: "title"), mock.patch.object(t, "identify_row", lambda y: self.file.stem), \
                    mock.patch.object(t, "bbox", lambda *a: (100, 5, 400, 24)), mock.patch.object(page, "dev_talk") as opened:
                page._sign_clicked(mock.Mock(x=x, y=9, state=0))
                app.update()
                self.assertEqual(opened.called, want)

    def test_signs_are_hidden_but_kept(self):
        app = self.app
        t, text = app.txt_bug_ai, "### Ursache\n🔍 **Fett** und `code`, 2 * 3 * 4\nNormal"
        app._set_text(t, text)
        app.polish_ai()
        self.assertEqual(t.get("1.0", "end-1c"), text)                          # so wird gespeichert
        self.assertEqual(t.tk.call(t._w, "get", "-displaychars", "1.0", "end-1c"), "Ursache\n🔍 Fett und code, 2 * 3 * 4\nNormal")
        app.save_case()
        self.assertEqual(self.saved()["ai"], text)

    def test_case_from_the_analysis(self):
        app = self.app
        app._set_text(app.txt_bug_ai, "### Ursache\nAlt\nNebenbei: `STH_other.7` hat **keinen** Text.")
        app.side_case()
        self.assertIn("markieren", app.var_info.get())
        app.txt_bug_ai.tag_add("sel", "3.10", "3.end")
        app.side_case()
        new, = [f for f in app.CASES.glob("*.json") if f != self.file]
        d = json.loads(new.read_text(encoding="utf-8"))
        self.assertEqual((d["title"], app.case_id(create=False)), ("STH_other.7 hat keinen Text", self.file.stem))
        app.open_side_case()
        self.assertEqual(app.case_id(create=False), new.stem)

    def test_right_click_opens_the_case(self):
        app = self.app
        app.new_case()
        page = app.cases_page
        page.fill()
        page.tree.selection_set(self.file.stem)
        page.dev_talk()
        self.assertEqual((app.case_id(create=False), app._devtalk.case), (self.file.stem, self.file.stem))
        app._devtalk.close()



class WrongPlace(AppCase):
    """Der Text eines Entwicklers steckt in „KI-Analyse“ oder ist gerade auf dem Weg dorthin."""
    SAID = "tech_engineering_12901 - removed as legacy tech"

    def setUp(self):
        super().setUp()
        app = self.app
        app.txt_desc.insert("1.0", "tech_engineering_12901 und tech_engineering_12902 haben keinen Text")
        app.report_page.set_status("gemeldet")

    def shown(self):
        return self.app.txt_bug_ai.get("1.0", "end").strip()

    def test_the_paste_window_asks_and_moves_it(self):
        app = self.app
        win = app.paste_answer()
        win.var_who.set("")
        win.var_name.set("Russ")
        win.txt.insert("1.0", self.SAID)
        win.look()
        self.assertEqual((win.human.winfo_manager(), str(win.btn.cget("state"))), ("pack", "disabled"))
        win.is_ai()
        self.assertEqual((win.human.winfo_manager(), str(win.btn.cget("state"))), ("", "normal"))
        win.sure = False
        win.to_talk()
        self.assertFalse(win.winfo_exists())
        x, = app._dialog
        self.assertEqual((x["q"], x["who"], x["art"]), (self.SAID, "Russ", "gone"))
        self.assertEqual((self.shown(), app._last_bug_analysis), ("", ""))
        talk = app._devtalk
        self.assertIn("tech_engineering_12902", talk.lbl_part.cget("text"))                       # nur eine von zweien beantwortet
        self.assertNotIn("12901", talk.lbl_part.cget("text"))
        self.assertIn("nachsehen", talk.lbl_next.cget("text"))
        self.assertEqual(app.report_page.status, "gemeldet")                                      # umgestellt wird nur von Hand
        talk.close()

    def test_moved_later_the_earlier_analysis_comes_back(self):
        app, first = self.app, "### Ursache\nDer Schlüssel fehlt\n### Lösung\nErgänzen"
        for before in ([], [{"by": "lokal", "model": "m", "date": "", "text": first}]):
            app._dialog = []
            app._answers = [*before, {"by": "Russ", "model": "eingefügt", "date": "", "text": self.SAID}]
            app._last_bug_analysis, app._verdict = self.SAID, ""
            app._set_text(app.txt_bug_ai, self.SAID)
            app.save_case()
            with mock.patch("tkinter.messagebox.askyesno", lambda *a, **k: True):
                app.analysis_to_talk()
            self.assertEqual([(x["q"], x["who"]) for x in app._dialog], [(self.SAID, "Russ")])
            self.assertEqual((self.shown(), app._last_bug_analysis), (first, first) if before else ("", ""))
            self.assertEqual([x["by"] for x in app._answers], [x["by"] for x in before])
            app._devtalk.close()
            saved = json.loads((app.CASES / f"{app.case_id()}.json").read_text(encoding="utf-8"))
            self.assertEqual((len(saved["dialog"]), saved["analysis"]), (1, first if before else ""))

    def test_step_six(self):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", "Etwas fehlt")
        app._show_step()
        self.assertNotIn("talk", [r.key for r in caseview.rows(app)])
        self.assertNotEqual(app.steps.now, 6)
        app.report_page.set_status("gemeldet")
        app._show_step()
        self.assertEqual((app.steps.now, caseview.advice(app, 6)[1], "talk" in [r.key for r in caseview.rows(app)]), (6, "💬 Entwickler …", True))

    def test_the_button_stands_out_until_the_first_message(self):
        app = self.app
        app.refresh_cases()
        self.assertEqual({str(b.cget("style")) for b in app.btns_talk}, {"Accent.TButton"})
        app._dialog = [{"q": "Hi"}]
        app.refresh_cases()
        self.assertEqual({str(b.cget("style")) for b in app.btns_talk}, {"TButton"})


if __name__ == "__main__":
    unittest.main()
