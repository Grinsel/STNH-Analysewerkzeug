"""„Fehler, Vorschlag oder Frage?“ vor dem Melden (nature.py). Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cards  # noqa: E402
import nature  # noqa: E402
import tellrepo  # noqa: E402
from appcase import AppCase, NoKey  # noqa: E402


class Rules(unittest.TestCase):
    def test_what_sounds_like_it(self):
        for text in ("Das ist noch nicht eingebaut", "Ein Bild fehlt noch.", "Es gibt zu wenig Schiffe", "This is not\nimplemented yet", "too few slots"):
            self.assertTrue(nature.sounds(text), text)
        for text in ("Der Text fehlt", "Das Event kommt nie", "The bonus is missing", "Es bricht ab", ""):
            self.assertFalse(nature.sounds(text), text)

    def test_never_twice(self):
        self.assertEqual([nature.question(x) for x in ("Is this right?", "Question: Is this right?", "question about X")], ["Question: Is this right?", "Question: Is this right?", "question about X"])

    def test_the_ai_is_told(self):
        c = cards.Card("R", "k", "x", "?", [cards.Spot("a.txt:1", "foo = 1")])
        self.assertIn(nature.RULE, cards.prompt("M", "Probe", "", c, ""))


class InTheTool(AppCase):
    def fill(self, problem):
        app, r = self.app, self.app.report_page
        app.txt_desc.insert("1.0", "Undine")
        r.vars["title"].set("Undine slots")
        r._set(r.txt["problem"], problem)
        r.preview()
        return app, r

    def saved(self):
        return json.loads((self.app.CASES / f"{self.app.case_id()}.json").read_text(encoding="utf-8"))

    def test_once_per_case(self):
        app, r = self.fill("The bonus is wrong")
        self.assertFalse(r.row_nature.winfo_manager())
        r._set(r.txt["problem"], "Not implemented")
        r.preview()
        self.assertTrue(r.row_nature.winfo_manager())
        r.next_step()                                                           # er sperrt nichts
        self.assertEqual(r._step, 1)
        r.row_nature.btns[nature.BUG].invoke()
        self.assertFalse(r.row_nature.winfo_manager())
        f = app.CASES / f"{app.case_id()}.json"
        app.new_case()
        app._load_case(f)
        r.preview()
        self.assertFalse(r.row_nature.winfo_manager())
        self.assertEqual((self.saved()["nature"], r.vars["title_en"].get()), (True, ""))

    def test_question_and_suggestion(self):
        app, r = self.fill("Not implemented")
        r.row_nature.btns[nature.ASK].invoke()
        self.assertIn("Question: Undine slots", r.var_full_title.get())
        app.new_case()
        app, r = self.fill("Not implemented")
        with mock.patch("digest.to_suggestion") as made:
            r.row_nature.btns[nature.IDEA].invoke()
        made.assert_called_once_with(app)
        self.assertIn(r.status, ("", "Entwurf"))                                # noch nirgends gemeldet

    def test_a_missing_text_is_a_bug(self):
        app, r = self.fill("The text is not implemented")
        r.kind = "text"
        r.preview()
        self.assertFalse(r.row_nature.winfo_manager())

    def test_in_the_preview_for_the_repo(self):
        app, r = self.fill("Not implemented")
        r.set_status("gemeldet")
        r.preview()
        self.assertFalse(r.row_nature.winfo_manager())                          # im Forum steht er schon
        account = tellrepo.signin.Account(NoKey("Test"))
        w = tellrepo.Window(app, account)
        self.assertTrue(w.row_nature.winfo_manager())
        with mock.patch.object(tellrepo, "show") as again:
            w.row_nature.btns[nature.ASK].invoke()
            app.update()
        again.assert_called_once_with(app)
        w = tellrepo.Window(app, account)
        self.assertTrue(w.head.startswith("[Bug] Question: Undine"), w.head)
        self.assertFalse(w.row_nature.winfo_manager())
        w.close()

    def test_beginners_see_it_too(self):
        app, r = self.fill("Not implemented")
        app.set_mode("anfaenger")
        b = app.beginner
        b._show_report()
        self.assertTrue(b.row_nature.winfo_manager())
        b.row_nature.btns[nature.BUG].invoke()
        self.assertFalse(b.row_nature.winfo_manager())


if __name__ == "__main__":
    unittest.main()
