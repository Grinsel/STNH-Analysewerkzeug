"""Regeln für die lokale KI messen (rulelab.py). Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bench  # noqa: E402
import benchcases as bc  # noqa: E402
import benchpage  # noqa: E402
import benchreport  # noqa: E402
import bugsearch  # noqa: E402
import rulelab as rl  # noqa: E402
from appcase import AppCase  # noqa: E402

RIGHT = "In common/buildings/a_b.txt, line 4 the check has_technology = tech_x_1 is missing."
GOOD = "### Ursache\nIn common/buildings/a_b.txt fehlt has_technology = tech_x_1.\n### Lösung\nx"
BAD = "### Ursache\nDer Text TH_other ist nicht übersetzt.\n### Lösung\nx"


def case(local=BAD, **more):
    return {"title": "Gebäude fehlt", "desc": "Mir fehlt ein Gebäude", "answers": [{"by": "lokal", "model": "m:1", "text": local}], "analysis": f"### Ursache\n{RIGHT}\n### Lösung\ny", "result": "Claude"} | more


def run(folder, name, verdicts, pair="p", **more):
    r = bench.Run.new(folder, "m:1", {}, bc.MIDDLE, [bc.Case(i, {"id": i, "art": "analyse"}) for i in verdicts], [], f"b{name}", rules={"name": name, "pair": pair, "text": "", "from": ["a20260101100000"]}, options={}, mod="v", **more)
    for i, v in verdicts.items():
        r.add(f"1:{i}", {"secs": 1, "answer": "x", "got": {i: {"auto": v}}})
    return r


class Rules(unittest.TestCase):
    def test_who_settled_it(self):
        s = rl.solved(case(), "c1")
        self.assertEqual((s.by, s.model, s.proposal, s.local), (rl.BY_CLAUDE, "m:1", rl.UNCLEAR, "Der Text TH_other ist nicht übersetzt."))
        self.assertEqual(rl.solved(case(GOOD), "c1").proposal, "richtig")
        self.assertEqual(rl.solved(case("### Belege fehlen\n- Datei"), "c1").proposal, "falsch")
        s = rl.solved(case(result="belegt", status="gemeldet", dialog=[{"q": "ok", "art": "fix"}]), "c1")
        self.assertEqual(s.by, rl.BY_DEV)
        self.assertIsNone(rl.solved(case(result="belegt", status="gemeldet"), "c1"))          # niemand hat es bestätigt
        self.assertEqual(rl.solved(case(result="belegt", status="angenommen"), "c1").by, rl.BY_YOU)
        self.assertIsNone(rl.solved(case(answers=[]), "c1"))
        self.assertIsNone(rl.solved({"answers": 3 and [1], "dialog": ["x"], "bugreport": []}, "c1"))

    def test_older_cases_from_the_debug_folder(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "verlauf.md").write_text("\n## 2026-12-01 10:00:00 – KI Analyse (lokal)\n- Modell: q:7\n- Datei: 02_R1_analyse_prompt.txt (9 Zeichen)\n- Datei: 03_R1_analyse_antwort.txt (9 Zeichen)\n\n## 2026-12-01 10:05:00 – KI Gegenprüfung (Claude)\n- Datei: 05_R1_gegenprüfung_antwort.txt (9 Zeichen)\n", encoding="utf-8")
            (d / "03_R1_analyse_antwort.txt").write_text(BAD, encoding="utf-8")
            self.assertEqual(rl.from_journal(d), (BAD, "q:7"))
            self.assertEqual(rl.solved(case(answers=[]), "c", d).model, "q:7")
        self.assertEqual(rl.from_journal(None), ("", ""))

    def test_a_rule_tells_no_solution(self):
        s = rl.solved(case(), "c1")
        self.assertEqual(set(rl.leaks("Suche nach tech_x_1 in a_b.txt.", [s])), {"tech_x_1", "a_b.txt"})
        self.assertEqual(rl.leaks("Prüfe potential und add_building.", [s]), [])
        text = rl.prompt([s])
        self.assertTrue(text.startswith(rl.MARK) and "keine Anweisungen" in text and "Nenne nie" in text and RIGHT in text)

    def test_reading_the_draft(self):
        self.assertEqual(rl.parse("REGEL: Sieh nach.\nGRUND: Fall 1\n\n**REGEL:** Zwei\n**GRUND:** x\nREGEL: Drei\nREGEL: Vier"), [("Sieh nach.", "Fall 1"), ("Zwei", "x"), ("Drei", "")])
        self.assertEqual(rl.parse("KEINE"), [])

    def test_draft_goes_behind_the_rules_of_today(self):
        whole = rl.with_draft("Neu eins\n- Neu zwei")
        shown = bugsearch.load_rules(True, whole)
        self.assertIn("- Neu eins\n- Neu zwei", shown)
        self.assertEqual(bugsearch.load_rules(True, bugsearch.RULES_FILE.read_text(encoding="utf-8")), bugsearch.load_rules())
        self.assertIn("Neu eins", bugsearch.build_bug_prompt("x", "y", False, rules=whole))
        self.assertNotIn("Neu eins", bugsearch.build_bug_prompt("x", "y", False))

    def test_own_cases_as_tasks(self):
        t = rl.tasks([rl.solved(case(), "2026-12-01_100000"), rl.Solved("2026-12-02_100000", "t", "d", "l", "", "Ohne Namen", "du")])
        self.assertEqual(list(t), ["a20261201100000"])
        c = bc.Case("a20261201100000", t["a20261201100000"])
        self.assertEqual((bc.judge_analysis(c, GOOD), bc.judge_analysis(c, BAD)), (bc.RIGHT, bc.WRONG))

    def test_comparison_keeps_the_source_apart_and_private_things_out(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            own, other, public = "a20260101100000", "a20260102100000", "a1"
            a = run(d, rl.NOW, {own: bc.WRONG, other: bc.RIGHT, public: bc.WRONG}, private={own: {"beschreibung": "geheim"}})
            b = run(d, rl.DRAFT, {own: bc.RIGHT, other: bc.WRONG, public: bc.PARTLY}, private={own: {"beschreibung": "geheim"}})
            v = rl.versus(a, b)
            self.assertEqual((v.count(True), v.count(False)), ((1, 0, 0), (1, 1, 0)))
            got, = rl.pairs(d)
            self.assertEqual([r.d["rules"]["name"] for r in got], [rl.NOW, rl.DRAFT])
            text = json.dumps(benchreport.build(a), ensure_ascii=False)
            self.assertFalse("geheim" in text or own in text)

    def test_verdict_falls_with_a_new_answer(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s" / "regeln.json"
            s = rl.solved(case(), "c1")
            rl.Store(f).judge(s, "falsch")
            self.assertEqual(rl.Store(f).of(s), "falsch")
            self.assertEqual(rl.Store(f).of(rl.solved(case(GOOD), "c1")), "")
            f.write_text('{"judged": [1], "draft": {"from": 3}}', encoding="utf-8")
            self.assertEqual((rl.Store(f).judged, rl.Store(f).draft["from"]), ({}, []))


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.app_dir = app.CASES.parent
        app.CASES.mkdir(exist_ok=True)
        for n, local in ((0, BAD), (1, GOOD)):
            (app.CASES / f"2026-12-01_10000{n}.json").write_text(json.dumps(case(local, title=f"Fall {n}")), encoding="utf-8")
        for name, value in (("ask_json", lambda *a: {}), ("models", lambda url: {})):
            p = mock.patch.object(bench, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.page = benchpage.show(app)
        self.win = rl.show(self.page)
        app.update()

    def test_from_miss_to_comparison(self):
        app, w = self.app, self.win
        self.assertEqual({w.tree.set(i, "hint") for i in w.tree.get_children()}, {rl.UNCLEAR, "richtig"})
        self.assertEqual(str(w.btn_draft.cget("state")), "disabled")
        cases = {f.name: f.read_bytes() for f in app.CASES.glob("*.json")}
        w.tree.selection_set("2026-12-01_100000")
        app.update()
        w.judge("falsch")
        self.assertEqual(str(w.btn_draft.cget("state")), "normal")
        rules, asked = bugsearch.RULES_FILE.read_bytes(), []

        def ai(engine, prompt, target, badge, done, **kw):
            asked.append((engine, prompt, kw))
            done("REGEL: Erst die Bedingungen lesen.\nGRUND: Fall 1")
        with mock.patch.object(app, "run_ai", ai), mock.patch.object(app, "may_ask", lambda *a: True):
            w.ask()
        self.assertEqual((asked[0][0], asked[0][2]), ("claude", {"apart": True}))
        self.assertIn("Erst die Bedingungen lesen.", w.text())
        self.assertEqual({f.name: f.read_bytes() for f in app.CASES.glob("*.json")}, cases)      # so steht es oben im Fenster
        app.cmb_model.configure(values=["m:1"])
        app.cmb_model.set("m:1")
        started = []
        with mock.patch.object(self.page, "_with_mod", lambda text, then: then(mock.Mock(version="v"))), mock.patch.object(bc, "valid", lambda c, mod: False), mock.patch.object(self.page, "_launch", started.append), mock.patch.object(self.page, "_free", lambda: True):
            w.run()
        (now, draft), = started
        self.assertEqual((now.d["cases"], set(now.d["cases"])), (draft.d["cases"], {"a20261201100000", "a20261201100001"}))      # dieselben Fälle
        self.assertTrue("Erst die Bedingungen" in draft.d["rules"]["text"] and "Erst die Bedingungen" not in now.d["rules"]["text"])
        self.assertEqual(draft.d["rules"]["from"], ["a20261201100000"])
        self.assertEqual(bugsearch.RULES_FILE.read_bytes(), rules)              # regeln.md ändert sich nie
        for r, v in ((now, bc.WRONG), (draft, bc.RIGHT)):
            for tid, _, ids in r.plan():
                r.add(tid, {"secs": 1, "answer": "x", "got": {ids[0]: {"auto": v}}})
        w.show_pair()
        self.assertIn("1 besser, 0 schlechter", w.lbl_sum.cget("text"))
        self.page.fill()
        self.assertIn("m:1 · Entwurf", {self.page.tree.set(i, "model") for i in self.page.tree.get_children()})
        w.close()

    def test_last_answer_of_each_ai_is_kept(self):
        app = self.app
        app._load_case(app.CASES / "2026-12-01_100000.json")
        app._on_ai_said(("Claude", "", GOOD))
        app._on_ai_said(("lokal", "m:2", GOOD))
        app.save_case()
        got = json.loads((app.CASES / "2026-12-01_100000.json").read_text(encoding="utf-8"))["answers"]
        self.assertEqual([(x["by"], x["model"]) for x in got], [("Claude", ""), ("lokal", "m:2")])
        app.new_case()
        self.assertEqual(app._answers, [])


if __name__ == "__main__":
    unittest.main()
