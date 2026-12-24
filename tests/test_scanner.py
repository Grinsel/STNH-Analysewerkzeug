"""Tests für scanner.py mit einer winzigen erfundenen Mod. Start: python -m unittest discover tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import loclang  # noqa: E402
import scanner  # noqa: E402


def write(root: Path, rel: str, text: str, bom: bool = True) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8-sig" if bom else "utf-8")


class Tokenizer(unittest.TestCase):
    def test_tokens_and_lines(self):
        toks, lines = scanner.tokenize('a = { # Kommentar { }\n\n b >= "x # y"\n}\n#Ende')
        self.assertEqual(toks, ["a", "=", "{", "b", ">=", '"x # y"', "}"])
        self.assertEqual(lines, [1, 1, 1, 3, 3, 3, 4])

    def test_open_quote_stays_in_its_line(self):
        toks, lines = scanner.tokenize('a = "offen\nb = c')
        self.assertEqual(toks[-3:], ["b", "=", "c"])
        self.assertEqual(lines[-3:], [2, 2, 2])


class ScriptReferences(unittest.TestCase):
    def refs(self, text: str, folder: str, **kw):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.txt"
            p.write_text(text, encoding="utf-8")
            out: list = []
            scanner.scan_script_file(p, "x.txt", folder, out, **kw)
            return [(r.key, r.line) for r in out]

    def test_technology_with_modifier(self):
        text = "tech_a = {\n\tmodifier = {\n\t\tship_speed_mult = 0.1\n\t}\n}\n"
        self.assertEqual(self.refs(text, "technology"), [("mod_ship_speed_mult", 3), ("tech_a", 1), ("tech_a_desc", 1)])
        self.assertEqual(self.refs(text, "technology", only_modifiers=True), [("mod_ship_speed_mult", 3)])

    def test_weights_are_not_modifiers(self):
        text = "tech_a = {\n\tweight_modifier = {\n\t\tmodifier = { factor = 2 some_value = 3 }\n\t}\n}\n"
        self.assertEqual(self.refs(text, "technology"), [("tech_a", 1), ("tech_a_desc", 1)])

    def test_event_texts(self):
        text = 'country_event = {\n\tid = sth.1\n\ttitle = "sth.1.name"\n\toption = { name = sth.1.a }\n}\n'
        self.assertEqual(self.refs(text, "events"), [("sth.1.name", 3), ("sth.1.a", 4)])


class Analyse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.mod, self.game = Path(tmp.name) / "mod", Path(tmp.name) / "game"
        write(self.mod, "common/technology/t.txt", "tech_a = {}\ntech_missing = {}\n")
        write(self.game, "localisation/english/v_l_english.yml",
              'l_english:\n overridden:0 "$engine_only_ref$"\n mod_known_add:0 "Known"\n')
        write(self.game, "localisation/german/v_l_german.yml", 'l_german:\n mod_known_add:0 "Bekannt"\n')
        write(self.mod, "localisation/english/a_l_english.yml",
              'l_english:\n tech_a:0 "Alpha"\n tech_a_desc:0 "Alpha text"\n overridden:0 "Own"\n'
              ' uses_engine:0 "$engine_only_ref$"\n uses_dead:0 "$dead_ref$ $VALUE$ $SOME_VALUE$"\n'
              ' uses_mod:0 "$MOD_KNOWN_ADD$ $MOD_GONE_ADD|+0$"\n same:0 "Same"\n differs:0 "One"\n'
              ' XX_SHIP_Name:0 "A"\n')
        write(self.mod, "localisation/english/b_l_english.yml",
              'l_english:\n same:0 "Same"\n differs:0 "Two"\n XX_SHIP_Name:0 "B"\n')
        write(self.mod, "localisation/german/a_l_german.yml", 'l_german:\n tech_a:0 "Alfa"\n', bom=False)
        self.findings = scanner.analyse(self.mod, self.game)

    def by(self, status: str):
        return [f for f in self.findings if f.status == status]

    def test_missing_key(self):
        self.assertEqual([(f.key, f.line) for f in self.by("FEHLT_BEIDE")], [("tech_missing", 2)])

    def test_missing_bom(self):
        self.assertTrue(any("BOM" in f.hinweis for f in self.by("DATEI")))

    def test_dead_references(self):
        # $VALUE$/$SOME_VALUE$ setzt das Spiel ein; engine_only_ref benutzt Vanilla selbst (in einem überschriebenen Text)
        self.assertEqual([(f.key, f.hinweis.split("$")[1]) for f in self.by("VERWEIS")],
                         [("uses_dead", "dead_ref"), ("uses_mod", "MOD_GONE_ADD")])

    def test_only_contradicting_duplicates(self):
        found = self.by("DOPPELT")
        self.assertEqual([(f.key, f.file, f.line) for f in found],
                         [("differs", "localisation/english/b_l_english.yml", 3)])
        self.assertIn("“One”", found[0].text_en)
        self.assertIn("“Two”", found[0].text_en)


class Deterministic(unittest.TestCase):
    def test_same_result_for_every_hash_seed(self):
        """Das genannte Gegenstück darf nicht von Pythons Hash-Zufall abhängen."""
        with tempfile.TemporaryDirectory() as d:
            mod = Path(d)
            write(mod, "common/technology/t.txt", "tech_family_x = {}\n")
            write(mod, "localisation/english/a_l_english.yml",
                  "l_english:\n" + "".join(f' tech_family_{c}:0 "{c}"\n' for c in "abcdefgh"))
            code = ("import json, sys; sys.path.insert(0, sys.argv[1]); import scanner; "
                    "print(json.dumps([f.as_dict() for f in scanner.analyse(sys.argv[2])]))")
            outs = {subprocess.run([sys.executable, "-c", code, str(ROOT), d], capture_output=True, text=True,
                                   check=True, env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout
                    for seed in range(4)}
        self.assertEqual(len(outs), 1)
        hint = next(f["hinweis"] for f in json.loads(outs.pop()) if f["key"] == "tech_family_x")
        self.assertIn("tech_family_a", hint)



class OtherLanguage(unittest.TestCase):
    """Dieselbe Prüfung für eine andere Sprache als Deutsch."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.mod = Path(self.tmp.name)
        texts = {"english": {"a": "This is the first text", "b": "This is the second text", "c": "This is the third text", "NAME_x": "Foo"},
                 "russian": {"a": "Pervyj tekst", "b": "This is the second text", "NAME_x": "Foo"},
                 "german": {"a": "Das ist der erste Text", "b": "Zwei", "c": "Drei"}}
        for lang, entries in texts.items():
            d = self.mod / "localisation" / lang
            d.mkdir(parents=True)
            (d / f"t_l_{lang}.yml").write_text(f"l_{lang}:\n" + "".join(f' {k}:0 "{v}"\n' for k, v in entries.items()), encoding="utf-8-sig")
        (self.mod / "localisation" / "replace").mkdir()
        (self.mod / "common").mkdir()

    def test_available(self):
        self.assertEqual(loclang.available(self.mod), ["german", "russian"])
        self.assertEqual(loclang.available(self.mod / "fehlt"), [])
        self.assertEqual((loclang.name("klingon_two"), loclang.code("klingon_two")), ("Klingon Two", "KL"))

    def test_only_the_chosen_language_counts(self):
        index = []
        found = {(f.status, f.key): f for f in scanner.analyse(self.mod, index_out=index, lang="russian")}
        self.assertEqual(set(found), {("FEHLT_DE", "c"), ("UNUEBERSETZT", "b")})
        self.assertIn("Russisch", found["FEHLT_DE", "c"].hinweis)
        self.assertEqual(index[0].compared, 3)                       # NAME_x: Eigennamen bleiben gleich
        self.assertEqual(index[0].entries["german"]["c"].text, "Drei")    # für den Rest des Werkzeugs
        self.assertNotIn("russian", index[0].lower)

    def test_labels(self):
        self.assertEqual(loclang.adapt("Fehlt EN + DE", "russian"), "Fehlt EN + RU")
        self.assertEqual(loclang.adapt("German entry missing", "braz_por"), "Brazilian Portuguese entry missing")
        self.assertEqual(loclang.adapt("DE fehlt", "german"), "DE fehlt")


if __name__ == "__main__":
    unittest.main()
