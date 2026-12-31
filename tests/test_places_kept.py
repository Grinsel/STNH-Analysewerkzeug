"""Beim Umbau zu 2.0 geht nichts verloren: Jedes Fenster und jeder Knopf von 1.315.0 steht in places.json mit seinem neuen Platz (G325). Start: python -m unittest discover tests"""
import ast
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

import areas  # noqa: E402

PLACES = json.loads((Path(__file__).resolve().parent / "places.json").read_text(encoding="utf-8"))
# Beschriftungen, die inzwischen anders heißen: alt -> neu. Fällt eine Funktion wirklich weg, steht hier GONE und dahinter, wer das entschieden hat
MOVED: dict[str, str] = {}
GONE = "weg: "
OTHER = {"Start", "Kopf", "Einstellungen", "Unterste Zeile", "Kommt von selbst", "Überall", "Überall in Tabellen"}


def code() -> tuple[set[str], dict[str, str]]:
    """(alle Texte, Klasse -> ihre Basisklassen)"""
    texts, classes = set(), {}
    for f in ROOT.glob("*.py"):
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                texts.add(n.value)
            elif isinstance(n, ast.JoinedStr):
                texts.add("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values))
            elif isinstance(n, ast.ClassDef):
                classes[f"{f.stem}.{n.name}"] = " ".join(ast.unparse(b) for b in n.bases)
    return texts, classes


class Kept(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts, cls.classes = code()

    def there(self, label: str) -> bool:
        new = MOVED.get(label, label)
        pieces = [re.sub(r"^\W+", "", x) for x in re.split(r" / |:?\s*\(?\{\}\)?", new)]      # „🗑 Löschen … ({}) / {}“ ist im Code aus Teilen zusammengesetzt
        return new.startswith(GONE) or new in self.texts or all(any(x in t for t in self.texts) for x in pieces if x)

    def test_every_button_is_still_there(self):
        self.assertEqual([(c, x) for c, d in PLACES.items() for x in d["items"] if not self.there(x)], [])

    def test_every_window_is_still_there_and_new_ones_have_a_place(self):
        known = {c.partition(" ")[0] for c in PLACES}
        self.assertEqual([c for c in known if c not in self.classes and c not in MOVED], [])
        self.assertEqual([c for c, bases in self.classes.items() if "Toplevel" in bases and c not in known], [])

    def test_every_place_exists(self):
        names = {a.name.partition(" ")[2] for a in areas.AREAS} | OTHER
        self.assertEqual({d["place"] for d in PLACES.values() if d["place"].partition(" › ")[0] not in names}, set())


class Order(unittest.TestCase):
    def test_every_page_has_one_area(self):
        keys = [i.key for a in areas.AREAS for i in a.items]
        self.assertEqual(len(keys), len(set(keys)))

    def test_own_order_and_the_one_of_the_role(self):
        names = lambda cfg: [a.key for a in areas.order(cfg)]
        self.assertEqual(names({}), [a.key for a in areas.AREAS])
        self.assertEqual([k for k in names({"role": "dev"}) if k != "start"][0], "cases")
        self.assertEqual(names({"role": "dev", areas.ORDER: ["test"]})[0], "test")
        for bad in (None, "test", 7, [None, "gibt es nicht"]):
            self.assertEqual(set(names({areas.ORDER: bad})), {a.key for a in areas.AREAS})


if __name__ == "__main__":
    unittest.main()
