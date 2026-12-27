"""Sammelfälle aus der Großprüfung (collect.py). Start: python -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import cases  # noqa: E402
import collect  # noqa: E402
import followup  # noqa: E402
import report as rp  # noqa: E402
import sweep  # noqa: E402
import textrefs  # noqa: E402
from appcase import AppCase  # noqa: E402


def group(cause, *keys, level="sicher", kind="Auf Deutsch falsch"):
    g = sweep.Group(level, kind, cause)
    for n, k in enumerate(keys, 1):
        g.rows.append({"key": k, "name": "", "note": f"${cause}$ gibt es nicht", "english": f"`${cause}$` does not exist", "place": f"a/b_l_german.yml:{n}", "kind": kind, "cause": cause, "level": level})
    return g


FOUND = [group("TITEL", "desc_a"), group("Energie", "mod_b", "mod_c")]


class Rules(unittest.TestCase):
    def test_one_case_one_line_per_finding(self):
        d = collect.draft(textrefs, FOUND, "", "aaaa1111", "beta", "sweep")
        self.assertEqual(d["title"], "Verweise in Texten: Auf Deutsch falsch, 2 Ursachen, 3 Einträge")
        self.assertEqual(sum(x.startswith("- ") for x in d["desc"].split("\n")), 3)
        problem = d["bugreport"]["txt"]["problem"]
        self.assertEqual((problem.count("\n- "), "a/b_l_german.yml:2" in problem), (3, True))
        self.assertEqual(d["bugreport"]["vars"]["title_en"], "Text reference: wrong in German, 2 causes, 3 entries")
        self.assertEqual(collect.titles(textrefs, [group("X", "a"), group("Y", "b")])[0], "Verweise in Texten: Auf Deutsch falsch, 2 Funde")      # je Ursache ein Eintrag: eine Zahl genügt
        self.assertEqual(rp.german_left(problem), [])

    def test_a_suspicion_stays_one(self):
        d = collect.draft(textrefs, [group("X", "a", level="Verdacht")], "T", "", "beta", "sweep")
        self.assertIn("nur ein Verdacht", d["desc"])
        self.assertIn("not confirmed yet", d["bugreport"]["txt"]["problem"])

    def test_every_finding_is_recognised_later(self):
        d = collect.draft(textrefs, FOUND, "", "", "beta", "sweep")
        self.assertEqual(collect.fresh(d, FOUND), [])
        names = cases.case_names(d)
        self.assertTrue(all(k in names for g in FOUND for k in g.ids()))

    def test_adding_keeps_everything_and_doubles_nothing(self):
        old = {"desc": "Von Hand: desc_a ist falsch.", "status": "Entwurf", "log_ids": {"log 1": "x"}, "bugreport": {"txt": {"problem": "By hand: `desc_a`", "cause": "c"}}, "eigenes": 1}
        new = collect.append(old, FOUND, "26.12.2026")
        self.assertTrue(new["desc"].startswith("Von Hand: desc_a ist falsch.\n\nDazugekommen am 26.12.2026:\n- mod_b"))
        self.assertEqual((new["desc"].count("desc_a"), new["bugreport"]["txt"]["cause"], new["eigenes"], "log 1" in new["log_ids"]), (1, "c", 1, True))
        self.assertEqual(collect.fresh(new, FOUND), [])                          # auch der von Hand genannte gilt jetzt als bekannt
        self.assertEqual(collect.append(new, FOUND, "27.12.2026"), new)
        self.assertEqual(old["log_ids"], {"log 1": "x"})

    def test_key_inside_a_longer_one_does_not_count(self):
        self.assertFalse(collect._named("mod_b_mult und x.mod_b.desc", "mod_b"))
        self.assertTrue(collect._named("`mod_b`. Ende mod_b.", "mod_b"))

    def test_long_addition_is_split_for_discord(self):
        parts = rp.split_message(collect.addendum(textrefs, [group("X", *(f"schluessel_nummer_{n}" for n in range(80)))]))
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(rp.msg_len(p) <= 2000 for p in parts))
        self.assertEqual(sum(p.count("- `") for p in parts), 80)


class InTheTool(AppCase):
    def case(self, cid, **more):
        self.app.CASES.mkdir(exist_ok=True)
        f = self.app.CASES / f"{cid}.json"
        f.write_text(json.dumps({"when": "2026-12-01 10:00", "title": "Alt", "desc": "Alt", "status": "Entwurf"} | more), encoding="utf-8")
        self.app.refresh_cases()
        return f

    def test_new_case(self):
        got = []
        w = collect.Window(self.app, self.app, textrefs, FOUND, got.append)
        w.var_title.set("Mein Titel")
        w.btn.invoke()
        f, = self.app.CASES.glob("*.json")
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual((got, d["title"], d["status"], d["auto"]), ([f.stem], "Mein Titel", "Entwurf", "sweep"))
        self.assertFalse(w.winfo_exists())

    def test_added_to_the_open_case_without_losing_what_was_typed(self):
        app = self.app
        f = self.case("2026-12-01_100000")
        app._load_case(f)
        app.txt_desc.insert("end", " und eben getippt")
        w = collect.Window(app, app, textrefs, FOUND)
        w.cmb.current(0)
        w.var_new.set(False)
        w.show()
        w.btn.invoke()
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertIn("eben getippt", d["desc"])
        self.assertIn("mod_c", d["desc"])
        self.assertIn("mod_c", app.txt_desc.get("1.0", "end"))
        self.assertEqual(app.case_id(create=False), f.stem)

    def test_reported_case_gets_an_addition_to_copy(self):
        self.case("2026-12-01_100000", status="gemeldet", link="https://discord.com/channels/1/2/3")
        w = collect.Window(self.app, self.app, textrefs, FOUND)
        w.cmb.current(0)
        w.var_new.set(False)
        w.show()
        self.assertIn("schon gemeldet", w.lbl.cget("text"))
        w.btn.invoke()
        a, = [x for x in self.app.winfo_children() if isinstance(x, followup.Window)]
        a.btns[0].invoke()
        self.assertIn("More of the same", self.app.clipboard_get())
        x, = json.loads((self.app.CASES / "2026-12-01_100000.json").read_text(encoding="utf-8"))["adds"]
        self.assertEqual((x["by"], x["forum"]), (followup.MIDAS, False))
        a.close()
        w = collect.Window(self.app, self.app, textrefs, FOUND)
        w.cmb.current(0)
        w.var_new.set(False)
        w.show()
        self.assertEqual(str(w.btn.cget("state")), "disabled")                  # kennt schon alles
        w.destroy()


if __name__ == "__main__":
    unittest.main()
