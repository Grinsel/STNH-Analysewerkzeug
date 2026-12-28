"""Entwürfe zusammenlegen (merge.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import casefiles  # noqa: E402
import cases as cs  # noqa: E402
import merge  # noqa: E402
import precheck  # noqa: E402
import testplan  # noqa: E402
from appcase import AppCase  # noqa: E402

A, B, C = "2026-12-24_100000", "2026-12-24_110000", "2026-12-25_120000"


class Joined(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.files = casefiles.CaseFiles(self.base / "fallordner")

    def file(self, name, text=""):
        p = self.base / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text or name, encoding="utf-8")
        return str(p)

    def join(self, a, b, *more):
        data = dict(zip((A, B, C), (a, b, *more)))
        before = json.dumps(data)
        got = merge.joined(A, data, {A: "Titel A", B: "Titel B", C: "Titel C"}, self.files)
        self.assertEqual(json.dumps(data), before)           # die Vorlagen bleiben, wie sie sind
        return got

    def test_texts_once_and_nothing_lost(self):
        got = self.join({"desc": "Name fehlt.\n\nImmer.", "task": "Prüfe das"}, {"desc": "immer.\n\nAuch bei Undine.", "task": "Prüfe das"}, {"desc": "Name  fehlt.", "task": "Suche den Schlüssel"})
        self.assertEqual(got["desc"], "Name fehlt.\n\nImmer.\n\n— Aus dem Fall vom 24.12.2026: Titel B —\nAuch bei Undine.")
        self.assertEqual(got["task"], "Prüfe das\n\nSuche den Schlüssel")
        self.assertEqual([m["id"] for m in got["merged"]], [B, C])

    def test_the_report_of_the_main_case_stays_and_others_are_added(self):
        rep = lambda **k: {"bugreport": k}
        got = self.join(rep(vars={"title": "Mein Titel", "year": "2300", "empire": ""}, txt={"problem": "Es fehlt.", "fix": ""}, german={"problem": "Deutsch A"}),
                        rep(vars={"title": "Anderer", "year": "2400", "empire": "Borg", "mod_version": "x"}, txt={"problem": "Es fehlt.\n\nImmer.", "fix": "So geht es."}, german={"problem": "Deutsch B"}))["bugreport"]
        self.assertEqual(got["vars"], {"title": "Mein Titel", "year": "2300", "empire": "Borg", "mod_version": "x"})
        self.assertEqual(got["txt"], {"problem": "Es fehlt.\n\nImmer.", "fix": "So geht es."})
        self.assertEqual(got["german"], {"problem": "Deutsch A\n\nDeutsch B"})
        got = self.join(rep(vars={"year": "2300"}), rep(vars={"year": "2400"}))
        self.assertIn("Jahr: 2400", got["desc"])             # ein Widerspruch wird nicht verschluckt
        self.assertEqual(got["bugreport"]["vars"]["title"], "Titel A")

    def test_attachments_by_content(self):
        a, twin, b = self.file("a.png"), self.file("x/a2.png", "a.png"), self.file("b.png")
        got = self.join({"images": [a]}, {"images": [twin, b], "image": b}, {"images": [str(self.base / "weg.png")]})
        self.assertEqual((got["images"], got["bugreport"]["shots_own"]), ([a, b], False))
        got = self.join({"images": [a]}, {"bugreport": {"shots": [b]}})["bugreport"]
        self.assertEqual((got["shots"], got["shots_own"]), ([a, b], True))
        got = self.join({"images": [a], "bugreport": {"shots": [], "shots_used": True}}, {"images": [b]})["bugreport"]
        self.assertEqual(got["shots"], [b])                  # was im Hauptfall entfernt wurde, kommt nicht wieder

    def test_an_overwritten_autosave_comes_as_it_was(self):
        save = self.file("autosave.sav", "Stand von B")
        self.files.sync(B, [Path(save)])
        self.file("autosave.sav", "Stand von A")
        self.files.sync(A, [Path(save)])
        got = self.join({"bugreport": {"saves": [save]}}, {"bugreport": {"saves": [save], "save_links": {save: "https://x"}}})["bugreport"]
        self.assertEqual(len(got["saves"]), 2)
        self.assertEqual((Path(got["saves"][0]).read_text(encoding="utf-8"), got["saves"][1]), ("Stand von B", save))      # der des Hauptfalls bleibt der letzte
        self.assertEqual(got["save_links"], {got["saves"][0]: "https://x"})

    def test_search_terms(self):
        a = {"desc": "Der „Transporterraum“ fehlt", "terms": "Transporterraum"}
        self.assertEqual(self.join(a, {"desc": "x"})["terms"], "")                            # selbst gebildet: entsteht neu
        self.assertEqual(self.join(a | {"terms": "eigener Begriff"}, {"desc": "x", "terms": "noch einer"})["terms"], "eigener Begriff, noch einer")

    def test_the_old_analysis_stays_readable(self):
        got = self.join({"ai": "Alte Antwort", "ctx": f"{precheck.HEAD}\nx", "triage": {"way": "nur lokal", "same": [B], "wait": "prüfen"}}, {})
        self.assertEqual(got["ai"], f"{merge.OLD}\n\nAlte Antwort")
        self.assertNotIn(precheck.HEAD, got["ctx"])          # „Lokal analysieren“ sucht also zuerst neu
        self.assertEqual(got["triage"], {"way": "nur lokal"})
        self.assertEqual(merge.joined(A, {A: got, B: {}}, {}, self.files)["ai"].count(merge.OLD), 1)


class InTheTool(AppCase):
    def case(self, text, *pics, title=""):
        app = self.app
        app.new_case()
        app._auto_read = lambda *a: None
        app.show_image = lambda p: app.var_image.set(str(p or ""))
        app.txt_desc.insert("1.0", text)
        app.report_page.vars["title"].set(title)
        for name in pics:
            p = app.CASES.parent / name
            p.write_text(name, encoding="utf-8")
            app.set_image(p)
        app.save_case()
        return app.case_id()

    def saved(self, cid, archived=False):
        return json.loads((self.app.CASES / ("_archiv" if archived else "") / f"{cid}.json").read_text(encoding="utf-8"))

    def open(self, *ids):
        page = self.app.cases_page
        page.fill()
        page.tree.selection_set(ids)
        return page.join()

    def test_from_the_list_to_the_archive_and_back(self):
        self.app.cfg["archive"] = "show"
        app = self.app
        a, b = self.case("Name fehlt", "a.png", title="Hauptsache"), self.case("Auch bei Undine", "b.png", title="Nebensache")
        app.txt_desc.insert("end", ", eben getippt")         # b ist offen
        w = self.open(a, b)
        w.var_main.set(a)
        w.show()
        text = w.txt.get("1.0", "end")
        for x in ("Titel: Hauptsache", "Auch bei Undine, eben getippt", "a.png, + b.png", "Nebensache"):
            self.assertIn(x, text)
        self.assertEqual((self.saved(a)["desc"], self.saved(b)["desc"]), ("Name fehlt", "Auch bei Undine, eben getippt"))       # die Vorschau ändert nichts
        before = self.saved(b)
        w.go()
        self.assertFalse(w.winfo_exists())
        got = self.saved(a)
        self.assertIn("Auch bei Undine, eben getippt", got["desc"])
        self.assertEqual({p.name for p in app.files.copies(a).values()}, {"a.png", "b.png"})
        self.assertEqual({p.name for p in app.files.copies(b).values()}, {"b.png"})
        self.assertFalse((app.CASES / f"{b}.json").exists())
        other = self.saved(b, True)
        self.assertEqual(other.pop("merged_into"), {"id": a, "title": "Hauptsache"})
        self.assertEqual({**other, "when": ""}, {**before, "when": ""})      # sonst unverändert. Zwischen beidem kann eine Minute umspringen
        self.assertEqual((app.case_id(), app.txt_desc.get("1.0", "end").strip()), (a, got["desc"]))       # einer der beiden war offen: jetzt der Hauptfall
        app.cases_page.fill()
        self.assertIn("→ Hauptsache", app.cases_page.tree.set(b, "where"))
        app.txt_desc.insert("end", "!")
        app.save_case()
        self.assertEqual(self.saved(a)["merged"][0]["id"], b)                                 # überlebt das nächste Speichern
        app.open_case_file(app.CASES / "_archiv" / f"{b}.json")
        self.assertIn("„Hauptsache“", app.var_info.get())
        app.save_case()
        self.assertEqual(self.saved(b)["merged_into"]["id"], a)
        app.new_case()
        self.assertEqual((app._merged, app._merged_into), ([], {}))

    def test_the_test_plan_points_to_the_main_case(self):
        app = self.app
        a, b, c = self.case("eins"), self.case("zwei"), self.case("drei")
        file = app.CASES.parent / "testplan.json"
        plan = testplan.Plan(file)
        for case in (b, c, ""):
            plan.add(title=f"Punkt {case}", case=case, made="zwei", note="getippt")
        plan.save()
        w = self.open(a, b)
        w.var_main.set(a)
        w.go()
        points = testplan.Plan(file).points
        self.assertEqual([(p["case"], p["made"], p["note"]) for p in points], [(a, "", "getippt"), (c, "zwei", "getippt"), ("", "zwei", "getippt")])
        self.assertIn("1 Punkt jetzt auf den Hauptfall", app.var_info.get())
        win = testplan.Window(app, testplan.Plan(file))      # jetzt mit offenem Fenster, das seinen Stand sonst später zurückschriebe
        app._testplan = win
        w = self.open(a, c)
        w.var_main.set(a)
        w.go()
        self.assertEqual([p["case"] for p in win.plan.points], [a, a, ""])
        self.assertEqual([p["case"] for p in testplan.Plan(file).points], [a, a, ""])
        self.assertEqual(win.case_file(win.plan.points[1]), app.CASES / f"{a}.json")
        file.write_text("kein Testplan", encoding="utf-8")
        app._testplan = None
        self.assertEqual(app.plan_points_to(["x"], a), 0)
        self.assertTrue(file.is_file())

    def test_another_open_case_stays_open(self):
        a, b, c = self.case("eins"), self.case("zwei"), self.case("drei")
        self.app.txt_desc.insert("end", " und mehr")
        self.open(a, b).go()
        self.assertEqual((self.app.case_id(), self.app.txt_desc.get("1.0", "end").strip()), (c, "drei und mehr"))
        self.assertEqual(self.saved(c)["desc"], "drei und mehr")

    def test_what_does_not_go(self):
        app = self.app
        a, b = self.case("eins"), self.case("zwei")
        self.assertIsNone(self.open(a))
        self.assertIn("mindestens zwei", app.var_info.get())
        cs.write_fields(app.CASES / f"{a}.json", status="gemeldet")
        app.refresh_cases()
        self.assertIsNone(self.open(a, b))
        self.assertIn("nur mit Entwürfen", app.var_info.get())
        cs.write_fields(app.CASES / f"{a}.json", status="Entwurf")
        app.refresh_cases()
        app._busy = True
        self.assertIsNone(self.open(a, b))
        app._busy = False
        w = self.open(a, b)
        app._busy = True                                     # inzwischen arbeitet die KI
        w.go()
        self.assertTrue(w.winfo_exists())
        app._busy = False

    def test_a_failure_changes_nothing(self):
        app = self.app
        a, b = self.case("eins", "a.png"), self.case("zwei", "b.png")
        old = self.saved(a), self.saved(b)
        w = self.open(a, b)
        w.var_main.set(a)
        with mock.patch.object(app.files, "_copy", side_effect=OSError):
            w.go()
        self.assertIn("Nichts geändert", w.var_info.get())
        write = merge.caseflow.write

        def full(path, data):
            if "merged" in data:
                raise OSError("voll")
            write(path, data)
        with mock.patch.object(merge.caseflow, "write", full):
            w.go()
        self.assertIn("voll", w.var_info.get())
        timeless = lambda d: {k: v for k, v in d.items() if k != "when"}                       # der offene Fall wird dabei gespeichert, vielleicht schon in der nächsten Minute
        self.assertEqual(([timeless(self.saved(x)) for x in (a, b)], app.case_id()), ([timeless(d) for d in old], b))


if __name__ == "__main__":
    unittest.main()
