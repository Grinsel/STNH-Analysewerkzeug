"""„Es fehlt …“ gilt nur, wenn danach gesucht wurde. Start: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chain  # noqa: E402
import lang  # noqa: E402

FALSE = "### Ursache\nIn Zeile 956 fehlt die Bedingung `is_planet_class = pc_proto_bio`.\n### Lösung\nEinfügen."


class Missing(unittest.TestCase):
    def test_needs_a_search_for_it(self):
        got = chain.check_claims(None, FALSE, "", [])
        self.assertEqual(got, ["Die KI behauptet, dass etwas fehlt, hat aber nicht danach gesucht: is_planet_class, pc_proto_bio"])
        self.assertEqual(chain.check_claims(None, FALSE, "", ["suche etwas_anderes"]), got)
        self.assertEqual(chain.check_claims(None, FALSE, "", ["suche PC_proto_bio, mod/common"]), [])
        self.assertEqual(chain.check_claims(None, FALSE, "", None), [])           # Modell ohne Werkzeuge: wie bisher

    def test_what_counts_as_a_claim(self):
        for text in ("Es gibt keinen Link mit from = pc_arid.", "Das Flag has_foo_flag wird nirgends gesetzt.", "foo_bar_x existiert nicht.",
                     "foo_bar_x ist nicht definiert", "Das Flag has_foo_flag wird nie gesetzt.", "foo_bar_x wird im ganzen Mod niemals irgendwo gespeichert.",
                     "foo_bar_x kommt nicht vor.", "Der Name foo_bar_x kommt in den Skripten der Mod nicht vor.", "foo_bar_x steht nirgendwo.",
                     "The flag foo_bar_x is never set.", "foo_bar_x does not exist", "There is no such thing, foo_bar_x is missing."):
            self.assertTrue(chain.unsearched(text, [], ""), text)
        for text in ("foo_bar_x ist fehlerhaft.", "foo_bar_x wird nie falsch angezeigt.", "Es kommt vor, dass foo_bar_x zu früh kommt.", "foo_bar_x is set twice.", "Das ist kein Fehler, foo_bar_x ist so gewollt.", "Es fehlt eine Bedingung.", "foo_bar_x sperrt es.\nDer Name fehlt.",
                     "In common/foo_bar/x_y.txt fehlt etwas.", ""):
            self.assertEqual(chain.unsearched(text, [], ""), [], text)

    def test_what_the_program_found_missing_is_proven(self):
        self.assertEqual(chain.unsearched("foo_bar_x fehlt.", [], "GESICHERTER BEFUND: foo_bar_x ist nicht vorhanden"), [])
        self.assertTrue(chain.unsearched("foo_bar_x fehlt.", [], "foo_bar_x = yes\netwas anderes fehlt"))

    def test_translated(self):
        lang.load()
        self.addCleanup(setattr, lang, "current", lang.current)
        lang.current = "en"
        self.assertEqual(lang.tr(chain.unsearched("foo_bar_x fehlt.", [], "")[0]), "The AI claims that something is missing but never searched for it: foo_bar_x")


if __name__ == "__main__":
    unittest.main()
