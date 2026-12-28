"""Grenzen aus Runde 25: Die Testmod schreibt nur in ihren Ordner, und kein Text von anderen hält das Werkzeug auf. Start: python -m unittest discover tests"""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import cards  # noqa: E402
import classfit  # noqa: E402
import cleansave  # noqa: E402
import costmods  # noqa: E402
import devtalk  # noqa: E402
import english  # noqa: E402
import jobnames  # noqa: E402
import nature  # noqa: E402
import newgame  # noqa: E402
import proposals  # noqa: E402
import reposync  # noqa: E402
import scriptfile  # noqa: E402
import sweep  # noqa: E402
import testmod  # noqa: E402
import testplan  # noqa: E402
import timeline  # noqa: E402
import trouble  # noqa: E402
import weapons  # noqa: E402


def link(place: Path, target: Path) -> bool:
    """Verknüpfung auf einen Ordner. Unter Windows geht das auch ohne besondere Rechte."""
    try:
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(target), str(place))
        else:
            os.symlink(target, place, target_is_directory=True)
        return True
    except (OSError, AttributeError, ImportError):
        return False


class OnlyTheTestMod(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.mod = self.base / "mod" / "beta"
        (self.mod / "common").mkdir(parents=True)
        (self.mod / "common" / "a.txt").write_text("a = 1\n", encoding="utf-8")
        self.tm = testmod.TestMod(self.mod)

    def same(self):
        self.assertEqual([(p.relative_to(self.mod).as_posix(), p.read_text(encoding="utf-8")) for p in self.mod.rglob("*") if p.is_file()], [("common/a.txt", "a = 1\n")])

    def test_as_usual(self):
        self.tm.setup()
        self.assertFalse(self.tm.linked)
        self.tm.add_file(self.mod / "common" / "a.txt")
        self.tm.set_loc("k", {"german": "x"})
        self.tm.remove_loc("k")
        self.assertEqual([x["rel"] for x in self.tm.status()], ["common/a.txt"])
        self.same()

    def test_the_folder_points_to_the_mod(self):
        if not link(self.tm.root, self.mod):
            self.skipTest("keine Verknüpfungen möglich")
        self.assertTrue(self.tm.linked)
        for write in (self.tm.setup, lambda: self.tm.add_file(self.mod / "common" / "a.txt"), lambda: self.tm.set_loc("k", {"german": "x"}), lambda: self.tm.own("common/a.txt")):
            self.assertRaises(ValueError, write)
        self.same()

    def test_a_folder_inside_points_somewhere_else(self):
        self.tm.setup()
        far = self.base / "fremd"
        far.mkdir()
        if not link(self.tm.root / "localisation", far):
            self.skipTest("keine Verknüpfungen möglich")
        self.assertRaises(ValueError, self.tm.set_loc, "k", {"german": "x"})
        self.assertEqual(list(far.iterdir()), [])

    def test_entries_that_lead_out_do_not_count(self):
        """Die Liste einer Testmod von jemand anderem."""
        self.tm.setup()
        bad = ["../../geheim.txt", "C:/Windows/x.txt", "//fremd/x/a.txt", "\\\\fremd\\x\\a.txt", "a/../../b.txt", "", "a.txt:b.txt", "/etc/x", " ", "x" * 500]
        self.tm.manifest_path.write_text(json.dumps({"files": {**{b: {} for b in bad}, "common/a.txt": {}, "common/b.txt": 3}, "loc": []}), encoding="utf-8")
        self.assertEqual([x["rel"] for x in self.tm.status()], ["common/a.txt"])
        self.assertEqual(self.tm.loc_entries(), {})
        for text in ("[]", "{", '{"files": 5}'):
            self.tm.manifest_path.write_text(text, encoding="utf-8")
            self.assertEqual((self.tm.status(), self.tm.loc_entries()), ([], {}))


class NeverStuck(unittest.TestCase):
    """Doppelt so viel Text darf nicht viermal so lange dauern."""

    def test_long_and_broken_texts(self):
        n = 20000
        for name, run in {"Kästen": lambda: proposals.parse("DATEI: x\nBISHER:\n```\na\n" * n), "Leerzeichen": lambda: proposals.parse("DATEI:" + " " * n), "Leerzeilen": lambda: proposals.parse("DATEI: x" + "\n" * n),
                          "Zäune": lambda: proposals.parse("DATEI: x\nBISHER:\n" + "```\n" * n), "Punkte": lambda: trouble.scrub("a." * n, ["max"]), "Mails": lambda: trouble.scrub("a.b-" * n, ["max"]), "Pfade": lambda: trouble.scrub("C:\\a b " * n, ["max"]),
                          "Schlüssel": lambda: trouble.scrub("basic " + "aB" * n + " key=" + "?key=" * n + "AQ." * n, ["max"]), "Adressen": lambda: trouble.scrub("fe80:" * n + "fd00::" * n, ["max"]), "Ordner": lambda: trouble.scrub("C:\\Users\\a " * n + "/home/" * n, ["max"]),
                          "Kennung": lambda: trouble.mark_of('File "' + "a" * n + '" line 3, in x\nValueError'), "Klammern": lambda: scriptfile.brackets("{" * n), "Karte": lambda: newgame.scenario("a = {\n" + "system = { id = 1 " * n, "a = {\n"),
                          "Tabelle": lambda: weapons.table("key;a\n" + ";" * n), "Nachricht": lambda: devtalk.missing("a.b" * n, ["a.b"]), "Anführungszeichen": lambda: english.mask("„" * n + "»" * n + "`" * n, []),
                          "Testliste": lambda: testplan.parse(" " * n + "[\n" + "- " * n), "Skript": lambda: classfit.given({"events/a.txt": ["a = { " * n + "add_trait = x"]}),
                          "Antwort auf eine Karte": lambda: cards.read(cards.Card("r", "k", "c", "q", [cards.Spot("a:1", "x" * n)]), 'P1 | ja | "' + "x…" * n + '" | ' + "|" * n, sweep.quoted), "Kosten": lambda: costmods.USED.findall("a_cost_" * n + " = " + "b" * n),
                          "Liste der Spieler": lambda: (cleansave.rename(b"\nplayer={" * n * 5), cleansave.PLAYERS.search(b"\nplayer=" + b" " * n * 5)), "Kommentare": lambda: (reposync.ORDER.sub("", "*" * n + "\n" * n + "status" * n), devtalk.guess("this is " * n + "a" * n)), "Vorschlag": lambda: nature.sounds("nicht " * n + "zu" + " " * n),
                          "Namen": lambda: (jobnames.SHOWN.findall("[" + "a" * n + ".Get" * n), jobnames.TAGS.sub("", "[" * n + "$" * n)), "Flotten": lambda: timeline._fleets("\nfleet=\n{" + "\n\t1=\n\t{\n\t\tships= {1 " * n + "\n}")}.items():
            t0 = time.perf_counter()
            run()
            self.assertLess(time.perf_counter() - t0, 2, name)


if __name__ == "__main__":
    unittest.main()
