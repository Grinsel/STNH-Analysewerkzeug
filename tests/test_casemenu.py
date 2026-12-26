"""Aus „Meldungen“ einen Vorschlag machen. Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import digest  # noqa: E402
import suggest  # noqa: E402
from appcase import AppCase  # noqa: E402

TITLE = "Anführer bekommen beim Aufstieg unpassende Eigenschaften angeboten"
MAKE, OPEN = "💡 Vorschlag daraus machen …", "↗ Vorschlag dazu öffnen"


class CaseMenu(AppCase):
    def case(self, text, status="Entwurf"):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", text)
        app.save_case()
        app.report_page.set_status(status)
        app.refresh_cases()
        return app.case_id()

    def entry(self, *ids):
        """(Text, Zustand, Aufruf) des Eintrags für diese markierten Fälle."""
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(ids)
        self.menu = m = page.menu()
        for i in range(m.index("end") + 1):
            if m.type(i) == "command" and m.entrycget(i, "label") in (MAKE, OPEN):
                return m.entrycget(i, "label"), str(m.entrycget(i, "state")), lambda: m.invoke(i)
        self.fail("kein Eintrag")

    def take(self, answer):
        """Vorschau ohne KI übernehmen und die Frage nach dem Archiv beantworten."""
        win, = [w for w in self.app.winfo_children() if isinstance(w, digest.ToSuggestion)]
        win.btn_plain.invoke()
        with mock.patch.object(digest.messagebox, "askyesno", return_value=answer) as ask:
            win.take()
            self.app.update()
        return ask.call_count

    def test_draft_becomes_a_suggestion_and_goes_to_the_archive(self):
        self.app.cfg["archive"] = "show"
        app = self.app
        first = self.case(TITLE + "\nAlles steht hier.")
        self.case("ein anderer")
        app.txt_desc.insert("end", " noch getippt")
        other = app.case_id()
        label, state, go = self.entry(first)
        self.assertEqual((label, state), (MAKE, "normal"))
        go()
        self.assertEqual(app.case_id(), first)
        self.assertIn("noch getippt", json.loads((app.CASES / f"{other}.json").read_text(encoding="utf-8"))["desc"])      # der offene Fall wurde vorher gespeichert
        self.assertEqual(self.take(True), 1)
        f, = app.SUGGESTIONS.glob("*.json")
        self.assertEqual((suggest.read(f).case, suggest.read(f).points[0].now), (first, TITLE + "\nAlles steht hier."))
        self.assertFalse((app.CASES / f"{first}.json").exists())
        kept = json.loads((app.CASES / "_archiv" / f"{first}.json").read_text(encoding="utf-8"))
        self.assertEqual((kept["desc"].strip(), kept["suggestion"]), (TITLE + "\nAlles steht hier.", f.stem))
        self.assertEqual(app._suggestion.file, f)
        app.close_suggestion()
        label, state, go = self.entry(first)                                                   # im Archiv, der Fall bleibt dort
        self.assertEqual((label, state), (OPEN, "normal"))
        go()
        self.assertEqual(app._suggestion.file, f)
        self.assertTrue((app.CASES / "_archiv" / f"{first}.json").exists())

    def test_no_keeps_everything_and_nobody_asks_for_a_sent_one(self):
        app = self.app
        a = self.case("Idee")
        self.entry(a)[2]()
        self.assertEqual(self.take(False), 1)
        self.assertTrue((app.CASES / f"{a}.json").exists())
        self.assertEqual((app.case_id(), app.report_page.status, self.entry(a)[0]), (a, "Entwurf", OPEN))
        b = self.case("schon gemeldet", "gemeldet")
        self.entry(b)[2]()
        self.assertEqual(self.take(True), 0)
        self.assertTrue((app.CASES / f"{b}.json").exists())

    def test_only_for_one_case(self):
        app = self.app
        a, b = self.case("a"), self.case("b")
        self.assertEqual(self.entry(a, b)[1], "disabled")
        app._busy = True
        self.assertEqual(self.entry(a)[1], "disabled")
        app._busy = False
        f = suggest.new_file(app.SUGGESTIONS)
        suggest.write(f, suggest.Suggestion(title="Idee"))
        app.refresh_cases()
        app.cases_page.fill()
        idea = next(i for i, c in app.cases_page.shown.items() if c.kind)
        self.assertEqual(self.entry(idea)[:2], (MAKE, "disabled"))


if __name__ == "__main__":
    unittest.main()
