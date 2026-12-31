"""Status passend zum Bug-Forum. Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import batch  # noqa: E402
import bundles  # noqa: E402
import cases  # noqa: E402
import devtalk  # noqa: E402
import look  # noqa: E402
import pullcase  # noqa: E402
import reposync  # noqa: E402
import retest  # noqa: E402
import rulelab  # noqa: E402
import tips  # noqa: E402
import verdicts  # noqa: E402
from appcase import AppCase  # noqa: E402

NEW = ("angenommen", "in Entwicklung behoben", "bitte nachtesten", "teilweise behoben", "Tester sagt: behoben", "so gewollt", "Bedienfehler")
LINK = "https://discord.com/channels/1/2/3"


class Names(unittest.TestCase):
    def test_order_and_names_in_the_forum(self):
        self.assertEqual(cases.STATUS, ("Entwurf", "bereit", "gemeldet", "angesehen", "bestätigt", "Rückfrage", *NEW, "behoben", "abgelehnt", "Duplikat"))
        self.assertEqual(cases.UNSENT, ("", "Entwurf", "bereit"))
        self.assertEqual({cases.FORUM[s] for s in cases.STATUS if s in cases.FORUM}, {"Open", "To be Fixed", "Fixed in Dev", "Pending Beta Testing", "Working as Intended", "User Error", "Closed"})
        self.assertIn("Pending Beta Testing", cases.in_forum("bitte nachtesten"))
        self.assertIn("gibt es im Forum nicht", cases.in_forum("bestätigt"))
        self.assertEqual(cases.in_forum(""), "")
        self.assertTrue(set(retest.OPEN) >= {"angenommen", "in Entwicklung behoben", "bitte nachtesten"} and not set(retest.OPEN) & {"so gewollt", "Bedienfehler", "behoben"})

    def test_tester_says_fixed_is_neither_reported_nor_closed(self):
        t = cases.TESTED
        self.assertEqual((cases.FORUM[t], pullcase.STATUS["tester says fixed"], reposync.SHOWN[t]), ("Pending Beta Testing", t, "Tester Says Fixed"))
        self.assertEqual([reposync.further(t, x) for x in ("gemeldet", "bitte nachtesten", "behoben", "so gewollt", t)], [reposync.MINE, reposync.MINE, reposync.THEIRS, "", ""])
        self.assertEqual(reposync.status({"status": "tester says fixed"}), t)
        self.assertTrue(t in retest.OPEN and t in rulelab.SETTLED and t in verdicts.RIGHT and t not in bundles.CLOSED)
        self.assertEqual((devtalk.fits("test", t), devtalk.fits("built", t)), ("", ""))
        self.assertNotIn("nachtesten", devtalk.standing([{"q": "x", "art": "test"}], t, True))
        self.assertNotIn(look.pill(t), (look.pill("behoben"), look.pill("gemeldet"), look.pill("bitte nachtesten"), None))
        self.assertEqual(set(cases.STATUS), set(look.PILLS))                                 # jeder Status hat ein Schild

    def test_partly_fixed_is_written_the_same_way_in_the_repo(self):
        p = cases.PARTLY
        self.assertEqual((p, reposync.SHOWN[p], pullcase.STATUS["partly fixed"], look.pill(p)), ("teilweise behoben", "Partly Fixed", p, ("#8822ff", "#ffffff")))
        self.assertEqual([reposync.further(p, x) for x in ("bitte nachtesten", cases.TESTED, "behoben", "abgelehnt", p)], [reposync.MINE, reposync.THEIRS, reposync.THEIRS, "", ""])
        self.assertTrue(p in retest.OPEN and p in rulelab.SETTLED and p in verdicts.RIGHT and p not in bundles.CLOSED and p not in cases.FORUM and p not in cases.UNSENT)
        self.assertEqual((devtalk.fits("fix", p), devtalk.fits("built", p), devtalk.fits("test", p)), ("", "in Entwicklung behoben", "bitte nachtesten"))      # das Team macht mit dem Rest weiter


class InTheTool(AppCase):
    def case(self, text, status):
        app = self.app
        app.new_case()
        app.txt_desc.insert("1.0", text)
        app.save_case()
        app.report_page.set_status(status)
        app.refresh_cases()
        return app.case_id()

    def saved(self, i):
        return json.loads((self.app.CASES / f"{i}.json").read_text(encoding="utf-8"))

    def test_new_ones_work_like_the_old_ones(self):
        app, page = self.app, self.app.cases_page
        ids = [self.case(s, s) for s in reversed(NEW)]
        page.sort_by("status")
        self.assertEqual(list(page.tree.get_children()), ids[::-1])
        for s in NEW:
            self.assertIn(s, page.cmb.cget("values"))
            self.assertIn(cases.with_forum(s), page.cmb_set.cget("values"))
            self.assertIn(cases.with_forum(s), app.report_page.cmb_status.cget("values"))
        page.cmb.current(page.filters.index("so gewollt"))
        page.fill()
        self.assertEqual([page.tree.set(i, "status") for i in page.tree.get_children()], ["so gewollt"])
        self.assertIn("so gewollt (1)", page.var_info.get())
        self.assertNotIn("abgelehnt", page.var_info.get())   # was es nicht gibt, füllt die Zeile nicht
        page.cmb.current(0)
        page.fill()
        page.tree.selection_set(ids[0])
        page.cmb_set.current(cases.STATUS.index("angenommen"))
        page.set_status()
        self.assertEqual(self.saved(ids[0])["status"], "angenommen")
        app._load_case(app.CASES / f"{ids[1]}.json")
        self.assertEqual(app.report_page.status, "so gewollt")
        app.report_page.var_link.set(LINK)
        app.report_page.link_entered()
        self.assertEqual(app.report_page.status, "so gewollt")                                # der Link ändert nur, was noch nicht im Forum war
        known = [c for c in app.known_cases]
        self.assertEqual(batch.split(known, "ollama", app.edition)[0], [])

    def test_name_of_the_forum_when_pointing_at_it(self):
        app, page = self.app, self.app.cases_page
        i = self.case("x", "in Entwicklung behoben")
        self.assertIn("Fixed in Dev", app.report_page.tip_status.text)
        self.assertIn("Pending Beta Testing", page.tip_set.text)
        page.fill()
        t = page.tree
        with mock.patch.object(t, "identify_region", lambda x, y: "cell"), mock.patch.object(t, "identify_column", lambda x: "#1"), mock.patch.object(t, "identify_row", lambda y: i):
            tag = next(x for x in t.bindtags() if x.startswith("Cell"))
            self.assertTrue(t.bind_class(tag, "<Motion>"))
            tip = tips.CellTip(t, "status", lambda row: cases.in_forum(page.shown[row].status))
            tip._moved(mock.Mock(x=5, y=5))
            self.assertIn("Fixed in Dev", tip.text)
            tip.hide()

    def test_asked_to_retest(self):
        app, page = self.app, self.app.cases_page
        page.show_retest(True)
        a, b = self.case("a", "bitte nachtesten"), self.case("b", "gemeldet")
        page.fill()
        self.assertEqual([page.tree.set(i, "retest") for i in (a, b)], ["im Forum erbeten", ""])
        page._retest_done({b: retest.Hint("v1", "v2", files=["events/a.txt"]), a: retest.Hint("v1", "v2", direct=["x.1 (events/a.txt)"])}, "v2", 0)
        self.assertEqual([page.tree.set(i, "retest") for i in (a, b)], ["im Forum erbeten, selbst geändert", "nur die Datei geändert"])
        self.assertIn("2 Fälle bitte", page.var_retest.get())
        page.sort_by("retest")
        self.assertEqual(page.tree.get_children()[0], a)
        for fixed, want in ((False, "bestätigt"), (True, cases.TESTED)):
            page._retest_done({}, "v2", 0)
            app.report_page.set_status("gemeldet")
            cases.write_fields(app.CASES / f"{a}.json", status="bitte nachtesten")
            app.refresh_cases()
            page.var_only.set(False)
            page.fill()
            page.tree.selection_set(a)
            page._show_hint()
            self.assertIn("bitten um einen Nachtest", page.var_hint.get())
            w = page.tested()
            w.var_version.set("v2")
            w.rows[0].var_works.set("yes" if fixed else "no")
            w.follow()                                      # das macht sonst der Klick
            self.assertTrue(w.record())
            w.close()
            self.assertEqual((self.saved(a)["status"], a in page.hints), (want, False))
        page.show_retest(False)                              # öffentliche Fassung
        cases.write_fields(app.CASES / f"{a}.json", status="bitte nachtesten")
        app.refresh_cases()
        page.fill()
        self.assertEqual(page.tree.set(a, "retest"), "")

    def test_in_english(self):
        app = self.app
        app.set_language("en")
        self.assertIn("in the forum: Pending Beta Testing", self.app.cases_page.tip_set.text)
        self.case("x", "bitte nachtesten")
        self.assertEqual(self.saved(app.case_id())["status"], "bitte nachtesten")             # gespeichert wird immer deutsch


if __name__ == "__main__":
    unittest.main()
