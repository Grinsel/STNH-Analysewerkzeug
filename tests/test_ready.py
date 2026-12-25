"""Status „bereit“: fertig, aber noch nicht im Forum. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import cases  # noqa: E402
import merge  # noqa: E402
import suggest  # noqa: E402
from appcase import AppCase  # noqa: E402

LINK = "https://discord.com/channels/1/2/3"


class Ready(AppCase):
    def case(self, text, status="Entwurf"):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", text)
        app.save_case()
        if status != "Entwurf":
            app.report_page.set_status(status)
        return app.case_id()

    def test_between_draft_and_reported(self):
        self.assertEqual(cases.STATUS[:3], ("Entwurf", "bereit", "gemeldet"))
        ids, page = [self.case("eins", "gemeldet"), self.case("zwei", "bereit"), self.case("drei")], self.app.cases_page
        self.app.refresh_cases()
        page.sort_by("status")
        self.assertEqual(list(page.tree.get_children()), ids[::-1])
        self.assertIn("bereit", page.cmb.cget("values"))
        self.assertIn("bereit", page.cmb_set.cget("values"))
        page.cmb.current(page.filters.index("bereit"))
        page.fill()
        self.assertEqual(page.tree.get_children(), (ids[1],))

    def test_the_link_makes_it_reported(self):
        app = self.app
        self.case("eins", "bereit")
        app.report_page.var_link.set(LINK)
        app.report_page.link_entered()
        self.assertEqual(app.report_page.status, "gemeldet")
        self.case("zwei", "abgelehnt")
        app.report_page.var_link.set(LINK)
        app.report_page.link_entered()
        self.assertEqual(app.report_page.status, "abgelehnt")

    def test_finished_reports_are_left_alone(self):
        a, b = self.case("eins", "bereit"), self.case("zwei")
        self.app.refresh_cases()
        known = {c.id: c for c in self.app.known_cases}
        todo, skipped = batch.split([known[a], known[b]], "ollama", self.app.edition)
        self.assertEqual(([c.id for c in todo], [(c.id, why) for c, why in skipped]), ([b], [(a, "schon bereit zum Melden")]))
        self.assertTrue(merge.fitting(list(known.values()))[1])
        self.assertNotIn("ACHTUNG", cases.delete_question([known[a]]))                        # im Forum steht davon noch nichts
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set((a,))
        self.assertIsNone(page.presort())
        self.assertIn("schon bereit zum Melden", self.app.var_info.get())

    def test_reported_ones_first_in_already_reported(self):
        make = lambda i, status: cases.Case(i, status, status, names={"x": "x"})
        got = cases.earlier({"x": "x"}, [make("1", "bereit"), make("2", "Entwurf"), make("3", "gemeldet")], "")
        self.assertEqual(got[0][0].id, "3")

    def test_suggestions_too(self):
        w = self.app.new_suggestion() or self.app.winfo_children()[-1]
        self.assertIsInstance(w, suggest.Window)
        w.s.status, w.s.title = "bereit", "T"
        w.vars["title"].set("T")
        w.vars["link"].set(LINK) if "link" in w.vars else setattr(w.s, "link", LINK)
        w.save()
        self.assertEqual(w.s.status, "gemeldet")


if __name__ == "__main__":
    unittest.main()
