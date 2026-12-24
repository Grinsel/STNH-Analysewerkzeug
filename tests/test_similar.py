"""Ähnliche Fehler suchen: Platzhalter ohne gespeichertes Ziel. Start: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import bugsearch  # noqa: E402
import cases  # noqa: E402
import deps  # noqa: E402
import scanner  # noqa: E402
import similar  # noqa: E402
from appcase import AppCase  # noqa: E402

EVENT = "country_event = {{\n\tid = t.{0}\n\tis_triggered_only = yes\n\tdesc = t.{0}.desc\n{1}\n}}\n"


class Find(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.texts, self.events = {}, []

    def put(self, rel, text):
        f = self.root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def event(self, n, text, script="", fired=True):
        self.texts[f"t.{n}.desc"] = text
        self.events.append(EVENT.format(n, script))
        if fired:
            self.events.append(f"country_event = {{\n\tid = t.9{n}\n\timmediate = {{ country_event = {{ id = t.{n} }} }}\n}}\n")

    def groups(self):
        self.put("mod/events/t.txt", "".join(self.events))
        self.put("mod/localisation/english/t_l_english.yml", "\ufeffl_english:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in self.texts.items()))
        self.put("game/localisation/english/v_l_english.yml", '\ufeffl_english:\n v:0 "[vanilla_thing.GetName] und [Root.GetName]"\n')
        self.put("game/common/x.txt", "x = { save_event_target_as = from_game }\n")
        index = scanner.build_loc_index(self.root / "mod", self.root / "game")
        search = bugsearch.ModSearch(self.root / "mod", index, self.root / "game")
        return similar.find(deps.Index(search, self.root / "game"), index.entries["english"], self.root / "game")

    def test_only_real_suspects(self):
        self.event(1, "Hallo [lost_one.GetName] und [Root.GetName], [This.Owner.GetName], [From.GetName], [GetDate]")
        self.event(2, "[saved_one.GetName] [Saved_One.GetName] [from_game.GetName] [vanilla_thing.GetName] [event_target:saved_one.GetName]", "\tsave_event_target_as = saved_one")
        self.event(3, "[by_param.GetName] [pre_by_part.GetName]", "\tmy_effect = { ZIEL = by_param TEIL = by_part }")
        self.put("mod/common/scripted_effects/e.txt", "my_effect = {\n\tsave_event_target_as = $ZIEL$\n\tsave_event_target_as = pre_$TEIL$\n}\n")
        self.texts["nobody.uses.this"] = "[lost_two.GetName]"
        got = self.groups()
        self.assertEqual([(g.names, [p.key for p in g.places]) for g in got], [(["lost_one"], ["t.1.desc"])])
        self.assertEqual((got[0].places[0].script, got[0].places[0].line, got[0].harmless), ("events/t.txt", 4, False))

    def test_same_cause_is_one_group(self):
        self.event(1, "[a_x.GetName]")
        self.event(2, "[a_x.GetName] [b_x.GetName]")
        self.event(3, "[b_x.GetName]")
        self.event(4, "[row_1.GetName]")
        self.event(5, "[row_2.GetName]")
        self.event(6, "[alone.GetName]")
        self.assertEqual(sorted((sorted(g.names), len(g.places)) for g in self.groups()), [(["a_x", "b_x"], 3), (["alone"], 1), (["row_1", "row_2"], 2)])

    def test_hints(self):
        self.event(1, "[in_comment.GetName]", "\t# save_event_target_as = in_comment")
        self.event(2, "[as_flag.GetName]", "\tset_country_flag = as_flag")
        self.event(3, "[only_checked.GetName]", "\ttrigger = { exists = event_target:only_checked }")
        self.event(4, "[never_seen.GetName]", fired=False)
        self.event(5, "[good_target_nme.GetName]", "\tsave_event_target_as = good_target_name")
        got = {g.names[0]: g for g in self.groups()}
        self.assertTrue(got["in_comment"].notes["in_comment"].startswith(similar.IN_COMMENT + ": events/t.txt:"))
        self.assertTrue(got["as_flag"].notes["as_flag"].startswith(similar.AS_FLAG))
        self.assertEqual([n for n, g in got.items() if g.harmless], ["never_seen", "only_checked"])
        self.assertTrue(got["never_seen"].unfired)
        self.assertEqual(got["good_target_nme"].like, {"good_target_nme": "good_target_name"})

    def test_fits(self):
        for text in ("Der Name des Reichs fehlt", "[Root.GetName] in x erscheint im Spiel LEER", "Im Titel ist eine leere Stelle", "The empire name is missing"):
            self.assertTrue(similar.fits(text), text)
        for text in ("Klasse M (Trocken) lässt sich nicht umwandeln", "Das Gebäude produziert nichts"):
            self.assertFalse(similar.fits(text), text)

    def test_drafts(self):
        self.event(1, "[lost_one.GetName]")
        self.event(2, "[lost_two.GetName]")
        folder, groups = self.root / "faelle", self.groups()
        folder.mkdir()
        (folder / "2026-01-01_000000.json").write_text(json.dumps({"desc": "Name fehlt in t.2", "title": "Alt", "status": "gemeldet"}), encoding="utf-8")
        index = cases.CaseIndex(folder)
        similar.mark_known(groups, index.all())
        self.assertEqual([(g.names[0], g.known) for g in groups], [("lost_one", ""), ("lost_two", "Alt (gemeldet)")])
        ids = similar.create(groups, folder, "abcd1234", "beta")
        self.assertEqual(len(ids), 1)                                # Bekanntes bekommt keinen neuen Entwurf
        c = next(c for c in index.all() if c.id == ids[0])
        self.assertEqual((c.auto, c.status, c.edition, c.since, c.described), (similar.AUTO, "Entwurf", "beta", "abcd1234", True))
        similar.mark_known(groups, index.all())
        self.assertTrue(all(g.known for g in groups))                # zweiter Lauf: nichts Neues

    def test_known_by_name_in_the_description_only(self):
        g = lambda n: similar.Group([n], [similar.Place("STH_mia_event.5.name", "x", "l.yml:1", [n])])
        with tempfile.TemporaryDirectory() as d:
            for i, desc in enumerate(("TH_mia_fleet_1", "Die Flotte fehlt")):
                (Path(d) / f"2026-12-24_00000{i}.json").write_text(json.dumps({"title": desc, "desc": desc, "status": "Entwurf"}), encoding="utf-8")
            groups = [g("TH_mia_fleet_1"), g("TH_mia_fleet"), g("fleet")]
            similar.mark_known(groups, cases.CaseIndex(Path(d)).all())
        self.assertEqual([x.known for x in groups], ["TH_mia_fleet_1 (Entwurf)", "", ""])


class InTheTool(AppCase):
    def test_kept_when_opened_and_deleted_together(self):
        app = self.app
        app.txt_desc.insert("1.0", "eigener Fall")
        app.save_case()
        own = app.case_id()
        g = [similar.Group([n], [similar.Place(f"{n}.1.desc", "x", "l.yml:1", [n])]) for n in ("ziel_a", "ziel_b", "ziel_c")]
        ids = similar.create(g, app.CASES, "aaaa1111", "beta")
        app.refresh_cases()
        page = app.cases_page
        page.show_auto(ids)
        self.assertEqual((set(page.shown), set(page.tree.selection())), (set(ids), set(ids)))
        app.open_case_file(app.CASES / f"{ids[0]}.json")             # öffnen und speichern: Kennzeichen bleibt
        app.report_page.set_status("gemeldet")
        app.new_case()
        self.assertEqual(app._auto, "")
        self.assertEqual({c.id for c in page.auto_drafts()}, set(ids[1:]))      # Gemeldetes wird nicht mitgelöscht
        self.assertEqual(next(c for c in app.known_cases if c.id == own).auto, "")


if __name__ == "__main__":
    unittest.main()
