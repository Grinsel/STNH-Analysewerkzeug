"""Einfache Rechtschreibprüfung (spell.py, winspell.py). Start: python -m unittest discover tests"""
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import spell  # noqa: E402
import winspell  # noqa: E402
from appcase import AppCase  # noqa: E402


class Book:
    """Attrappe: kennt nur diese Wörter. So laufen die Tests auch ohne Windows."""
    RIGHT = {"der", "bezirk", "fehlt", "im", "spiel", "text", "ist", "falsch"}

    def wrong(self, word):
        return word.lower() not in self.RIGHT

    def suggest(self, word, limit=5):
        return ["Bezirk"] if word.lower().startswith("bezi") else []


def words_(own=(), game=("machine", "work", "colour", "Undine")):
    with mock.patch.object(winspell, "open", lambda langs: {"de-DE": Book()}):
        w = spell.Words(list(own))
    w.learn(iter(game))
    return w


class Which(unittest.TestCase):
    def test_what_is_never_checked(self):
        text = ("Der building_x_1 und STH_borg.1007 in common/a.txt, C:\\Temp\\x, „Falshes Zitat“ \"Wrnog\", [Root.GetNaem], $MOD_X$, §Yfarbig§!, `coed`, https://x.yz/abc, HUD, MacBook, ab, 25x, autosave.sav Ende\n"
                "— Aus Screenshot gelesen —\nTEXT: Quatschh")
        self.assertEqual([w for _, w in spell.words(text)], ["Der", "und", "farbig", "Ende"])
        self.assertEqual(spell.words("Text\nBezirkk"), [(0, "Text"), (5, "Bezirkk")])

    def test_known_words(self):
        w = words_(own=["Quarkk"])
        for fine in ("Bezirk", "quarkk", "Machine", "machines", "worked", "working", "Colours", "undine", "savegame"):
            self.assertTrue(w.known(fine), fine)
        for bad in ("Bezirkk", "shiip", "colorr"):
            self.assertFalse(w.known(bad), bad)
        w.remember("shiip")
        self.assertTrue(w.known("Shiip"))
        self.assertEqual(w.suggest("Bezirkk")[0], "Bezirk")
        self.assertIn("Machine", w.suggest("Mashine"))

    @unittest.skipUnless(sys.platform == "win32", "nur Windows")
    def test_the_real_dictionary(self):
        books = winspell.open(["de-DE", "xx-XX"])
        self.assertIsInstance(books, dict)
        self.assertNotIn("xx-XX", books)
        if "de-DE" not in books:
            self.skipTest("kein deutsches Wörterbuch")
        self.assertEqual([books["de-DE"].wrong(w) for w in ("Bezirk", "Bezirkk")], [False, True])
        self.assertIn("Bezirk", books["de-DE"].suggest("Bezirkk"))


class Counting(unittest.TestCase):
    def test_an_emoji_counts_as_tk_counts_it(self):
        for version, want in ((8.6, 4), (9.0, 3)):
            with mock.patch.object(spell.tk, "TkVersion", version):
                self.assertEqual(spell._units("a🙂ü"), want)


class InTheTool(AppCase):
    def setUp(self):
        super().setUp()
        self.watch = self.app.spell
        self.watch.words = words_()

    def marked(self, t):
        got = [str(i) for i in t.tag_ranges(spell.FAULT)]
        return [t.get(a, b) for a, b in zip(got[::2], got[1::2])]

    def look(self):
        while not self.watch.look(wait=False):
            pass

    def test_underlined_and_corrected(self):
        app, t = self.app, self.app.txt_desc
        t.insert("1.0", "Der 🙂🙂 Bezirkk fehlt\nim 💬 Spiell. Der „Bezirkk“ building_shiip_1")
        self.look()
        self.assertEqual(self.marked(t), ["Bezirkk", "Spiell"])                               # trotz der Emojis an der richtigen Stelle
        self.assertEqual(t.get("1.0", "end").count("Bezirkk"), 2)                             # geändert ist nichts
        a, b = map(str, t.tag_ranges(spell.FAULT)[:2])
        m = self.watch.menu("Bezirkk", lambda new: self.watch._put_text(t, a, b, "Bezirkk", new))
        self.assertEqual((m.entrycget(0, "label"), m.entrycget("end", "label")), ("Bezirk", "Wort merken: Bezirkk"))
        m.invoke(0)
        self.assertTrue(t.get("1.0", "end").startswith("Der 🙂🙂 Bezirk fehlt"))
        self.look()
        self.assertEqual(self.marked(t), ["Spiell"])
        t.edit_undo()
        self.assertIn("Bezirkk fehlt", t.get("1.0", "end"))
        self.assertTrue(app.autosave.dirty)

    def test_remember_and_switch_off(self):
        app, r = self.app, self.app.report_page
        r.txt["problem"].insert("1.0", "shiip")
        self.look()
        self.assertEqual(self.marked(r.txt["problem"]), ["shiip"])
        with mock.patch.object(app, "save_cfg") as save:
            self.watch.remember("shiip")
        self.assertTrue(save.called and app.cfg["spell_words"] == ["shiip"])
        self.look()
        self.assertEqual(self.marked(r.txt["problem"]), [])
        r.txt["problem"].insert("end", " wrnog")
        self.look()
        app.cfg["spell"] = False
        self.watch.stop()
        self.assertEqual((self.marked(r.txt["problem"]), self.watch.on), ([], False))

    def test_title_field(self):
        app, e = self.app, self.app.ent_title
        e.insert(0, "Der Bezirkk fehlt")
        self.look()
        self.assertEqual(e.faults, [(4, "Bezirkk")])
        self.watch._put_entry(e, 4, "Bezirkk", "Bezirk")
        self.assertEqual(app.report_page.vars["title"].get(), "Der Bezirk fehlt")
        self.watch._put_entry(e, 4, "Bezirkk", "falsch")     # inzwischen geändert: nichts tun
        self.assertEqual(e.get(), "Der Bezirk fehlt")
        self.look()
        self.assertEqual(e.faults, [])

    def test_typing_is_not_slowed_down(self):
        t, w = self.app.txt_desc, self.watch.words
        t.insert("1.0", " ".join(f"wort{'abcdefghij'[n % 10]}{'klmnopqrst'[n // 10 % 10]}{'uvwxyz'[n // 100]}" for n in range(500)))
        looked = []
        with mock.patch.object(w, "known", side_effect=lambda x, real=w.known: looked.append(x) or real(x)):
            self.assertFalse(self.watch.look(wait=False))
            self.assertEqual(len(looked), spell.PORTION)     # kleine Portionen
        self.look()
        begin = time.perf_counter()
        for _ in range(20):
            self.watch.look(wait=False)                      # nichts geändert: kostet fast nichts
        self.assertLess(time.perf_counter() - begin, 1)
        with mock.patch.object(self.app, "focus_get_safe", lambda: t):
            t.delete("1.0", "end")
            t.insert("1.0", "Der Bezir")
            self.look()
            self.assertEqual(self.marked(t), [])             # das Wort an der Schreibmarke ist noch nicht fertig
            t.insert("insert", "kk ")
            self.look()
            self.assertEqual(self.marked(t), ["Bezirkk"])

    def test_without_a_german_dictionary(self):
        with mock.patch.object(winspell, "open", lambda langs: None):
            self.watch.words = None
            self.watch.start()
        self.assertEqual((self.watch.words.able, self.watch.job), (False, None))


if __name__ == "__main__":
    unittest.main()
