"""Tests für die Suche, aus der die lokale KI ihre Belege bekommt. Start: python -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bugsearch  # noqa: E402
import scanner  # noqa: E402

ARID, PROTO = "Klasse M (Trocken)", "Proto Bio-Masse"


class Search(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.mod = Path(tmp.name)
        for n in range(6):
            self.put(f"common/name_lists/A{n}.txt", "A = {\n\tplanet_names = {\n\t\tpc_arid = {\n\t\t\tnames = { Vulkan }\n\t\t}\n\t}\n}\n")
        for n in range(6):
            self.put(f"common/buildings/b{n}.txt", "building_%d = {\n\tpotential = { is_planet_class = pc_arid }\n}\n" % n)
        self.put("common/planet_classes/p.txt", "pc_arid = {\n\tclimate = dry\n}\npc_proto_bio = {\n\tclimate = none\n}\n")
        self.put("common/terraform/links.txt", "terraform_link = {\n\tfrom = pc_arid\n\tto = pc_proto_bio\n}\n")
        lines = [' pc_arid:0 "Klasse M (Trocken)"', ' pc_proto_bio:0 "Proto Bio-Masse"'] + [f' other_{n}:0 "Etwas ganz anderes {n}"' for n in range(50)]
        self.put("localisation/german/t_l_german.yml", "\ufeffl_german:\n" + "\n".join(lines) + "\n")
        self.s = bugsearch.ModSearch(self.mod, scanner.build_loc_index(self.mod, None))

    def put(self, rel, text):
        f = self.mod / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def look(self, desc, task=""):
        terms, found = bugsearch.extract_terms(desc), {}
        loc = bugsearch.merge_hits(self.s.search_loc(terms, found=found), self.s.search_loc(bugsearch.task_terms(task, terms), found=found))
        return loc, self.s.search_script([h.key for h in loc[:10]], found=found)

    def test_both_names_together_come_first(self):
        loc, hits = self.look(f"„{ARID}“ geht nicht", f"Warum kann ich ihn nicht in {PROTO} umwandeln?")
        self.assertEqual({h.key for h in loc}, {"pc_arid", "pc_proto_bio"})
        self.assertLess([h.file for h in hits].index("common/terraform/links.txt"), 4)
        self.assertEqual([h.file for h in hits if "name_lists" in h.file], [])

    def test_places_are_spread_over_folders(self):
        _, hits = self.look(f"„{ARID}“ geht nicht")
        self.assertEqual(len(hits), 4)
        self.assertEqual({h.file.split("/")[1] for h in hits[:3]}, {"planet_classes", "terraform", "buildings"})

    def test_name_lists_only_when_nothing_else(self):
        for f in self.mod.rglob("common/*/*.txt"):
            if "name_lists" not in f.parts:
                f.unlink()
        self.assertEqual(len(self.look(f"„{ARID}“ geht nicht")[1]), 4)

    def test_words_of_the_task(self):
        self.assertEqual(bugsearch.task_terms(f"Prüfe, ob „{PROTO}“ als Ziel im Skript vorgesehen ist")[0], PROTO)
        self.assertEqual(bugsearch.task_terms("Vergleiche mit Vanilla und nenne die Ursache"), [])
        self.assertEqual(bugsearch.task_terms("Stimmt STH_borg.12?"), [])
        self.assertEqual(bugsearch.task_terms("dilithium im tooltip"), ["dilithium"])          # diktiert, alles klein
        self.assertEqual(bugsearch.task_terms("Was macht Dilithium?", ["dilithium"]), [])      # steht schon in der Beschreibung

    def test_without_task_nothing_changes(self):
        loc = self.s.search_loc([ARID])
        self.assertEqual(bugsearch.merge_hits(loc, []), loc)

    def context(self, desc, task, **kw):
        loc, hits = self.look(desc, task)
        return bugsearch.build_context_text(desc, loc, hits, self.s, **kw)

    def many_links(self, n):
        link = lambda a, b: f"terraform_link = {{\n\tfrom = {a}\n\tto = {b}\n\tai_weight = {{\n\t\tCLASS_TO = {b}\n\t}}\n}}\n"
        self.put("common/terraform/links.txt", link("pc_arid", "pc_proto_bio") + "".join(link(f"pc_other_{i}", "pc_proto_bio") for i in range(n)))

    def test_every_place_in_a_shown_file(self):
        self.many_links(4)
        got = self.context(f"„{ARID}“ geht nicht", f"Warum kann ich ihn nicht in {PROTO} umwandeln?")
        for i in range(1, 4):                                        # der nullte Link ist als ganzer Block zu sehen
            a = 9 + 7 * i
            self.assertIn(f"- terraform_link, Zeile {a - 1}: {a} from = pc_other_{i} | {a + 1} to = pc_proto_bio | {a + 3} CLASS_TO = pc_proto_bio", got)
        self.assertNotIn("Zeile 1: 2 from", got)                     # steht schon im gezeigten Block

    def test_places_have_a_limit(self):
        self.many_links(300)
        got = self.s.other_places("common/terraform/links.txt", ["pc_proto_bio"], set())
        self.assertLess(len(got), 2300)
        self.assertIn("| auch 5", got)                               # zu viel für jede Zeile: die zweite je Block nur als Nummer
        self.assertRegex(got, r"- dazu \d+ weitere Zeilen: .* …$")

    def test_context_does_not_grow(self):
        self.many_links(300)
        for n in range(6):                                           # große Blöcke, damit der Kontext voll ist
            self.put(f"common/buildings/b{n}.txt", "building_%d = {\n\tpotential = { is_planet_class = pc_arid }\n%s}\n" % (n, "\tein_langer_name_ohne_bedeutung = 1\n" * 55))
        with mock.patch.object(bugsearch, "ROOMY", 0):
            args = (f"„{ARID}“ geht nicht", f"Warum kann ich ihn nicht in {PROTO} umwandeln?")
            new = self.context(*args)
            with mock.patch.object(bugsearch, "_with_places", lambda parts, *a: parts):
                old = self.context(*args)
        self.assertLessEqual(len(new), len(old))
        self.assertIn("Weitere Stellen", new)
        self.assertGreater(new.count("- (weitere Fundstelle)"), old.count("- (weitere Fundstelle)"))

    def test_prompt_has_a_limit(self):
        hits = [bugsearch.Hit("Skript", "x", "y" * 150, f"common/buildings/b{n % 6}.txt", 1, 5) for n in range(60)]
        self.put("common/buildings/b0.txt", "building_0 = {\n" + "\ta = 1\n" * 500 + "}\n")
        self.assertLessEqual(len(bugsearch.build_context_text("", [], hits, self.s, max_chars=1000)), 1100)


if __name__ == "__main__":
    unittest.main()
