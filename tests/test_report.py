"""Tests für den Weg nach Discord: kurzer Beitrag, Anhänge, Tastenkürzel. Start: python -m unittest discover tests"""
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import cases  # noqa: E402
import report as rp  # noqa: E402
import winhelp  # noqa: E402
from test_attach import PLAYERS, REST, save as savegame  # noqa: E402

LONG = "The event window shows an empty name. " * 80


class Edition(unittest.TestCase):
    def test_only_one_line_differs(self):
        beta, public, old = (rp.Report(title="T", mod_version="abc", problem="P", edition=e).body() for e in ("beta", "public", ""))
        self.assertIn("**Mod Edition:** Beta\n", beta)
        self.assertEqual(beta.replace("**Mod Edition:** Beta", "**Mod Edition:** Public (Steam Workshop)"), public)
        self.assertEqual(old, beta.replace("**Mod Edition:** Beta\n", ""))        # alte Fälle bleiben, wie sie waren


class GameMode(unittest.TestCase):
    def save(self, name):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        f = Path(tmp.name) / "a.sav"
        with zipfile.ZipFile(f, "w") as z:
            z.writestr("meta", f'version="v4.6.2"\nname="{name}"\ndate="2200.01.01"\n')
        return rp.read_save(f)

    def test_line_in_the_post(self):
        body = lambda m: rp.Report(title="T", problem="P", game_mode=m).body()
        self.assertIn("**Game Mode:** Singleplayer\n", body("single"))
        self.assertIn("**Game Mode:** Multiplayer\n", body("multi"))
        self.assertNotIn("Game Mode", body(""))                                  # alte Fälle bleiben, wie sie waren
        self.assertNotIn("Game Mode", body("Mehrspieler"))

    def test_read_from_the_save(self):
        got = [(i.game_mode, i.empire) for i in map(self.save, (
            "mp_\x13empire_star\x13 \x13navy_size\x13 \x11ADominion\x11! 2", "\x13navy_size\x13 \x11PGorn\x11!", "mp_Bajor", "Mpire of Man", ""))]
        self.assertEqual(got, [("multi", "Dominion 2"), ("single", "Gorn"), ("multi", "Bajor"), ("single", "Mpire of Man"), ("", "")])

    def test_number_of_the_run_is_not_part_of_the_name(self):
        for name, shown, realm in (("\x13empire_star\x13 \x11AUndine-Vorhut\x11! 3", "Undine-Vorhut 3", "Undine-Vorhut"), ("mp_\x11ADominion\x11! 12", "Dominion 12", "Dominion"),
                                   ("\x11ASektor 7\x11!", "Sektor 7", "Sektor 7"), ("\x11ASektor 7\x11! 2", "Sektor 7 2", "Sektor 7"),
                                   ("Spezies 8472", "Spezies 8472", "Spezies 8472"), ("\x11AGorn\x11!", "Gorn", "Gorn"), ("", "", "")):
            info = self.save(name)
            self.assertEqual((info.empire, info.realm), (shown, realm))

    def test_multiplayer_asks_for_the_log_not_the_console(self):
        r = lambda **kw: cases.checklist(rp.Report(title="T", problem="P", mod_version="a", **kw), [])[1]
        self.assertTrue(any("error.log" in x for x in r(game_mode="multi")))
        self.assertFalse(any("error.log" in x for x in r(game_mode="multi", logs=[Path("error.log")]) + r(game_mode="single")))


class ShortPost(unittest.TestCase):
    def test_small_report_stays_as_it_is(self):
        full = rp.Report(title="T", problem="Short.", fix="a = b")
        short = rp.Report(title="T", problem="Short.", fix="a = b", short=True)
        self.assertFalse(short.is_short())
        self.assertEqual(short.parts(), full.parts())

    def test_long_reports_become_one_valid_message(self):
        code = "\n".join(f"\tset_country_flag = flag_{i}" for i in range(200))
        texts = {"empty": "", "small": "Small.", "long": LONG, "no_space": "x" * 5000, "emoji": "😀" * 3000,
                 "markdown": "**Bold** list\n- item\n" * 200, "code": f"Before\n```txt\n{code}\n```\nafter"}
        for boxed in (True, False):
            for pn, p in texts.items():
                for cn, c in texts.items():
                    for fix, summary in (("", ""), ("a = b", ""), (code, ""), (code, "Result. Is this intended?")):
                        r = rp.Report(title="T", mod_version="abc", problem=p, cause=c, fix=fix, boxed=boxed, short=True,
                                      summary=summary)
                        if not r.is_short():
                            continue
                        with self.subTest(problem=pn, cause=cn, fix=len(fix), boxed=boxed):
                            parts = r.parts()
                            self.assertEqual(len(parts), 1)
                            self.assertLessEqual(rp.msg_len(parts[0]), rp.DISCORD_LIMIT)
                            self.assertEqual(parts[0].count("```") % 2, 0, "offener Codeblock")
                            self.assertIn(rp.DETAILS, parts[0])
                            self.assertIn(summary, parts[0])
                            self.assertEqual("**Suggested fix**" in parts[0], bool(fix))

    def test_long_cause_does_not_disappear(self):
        text = rp.Report(title="T", problem=LONG, cause=LONG, short=True).parts()[0]
        self.assertIn("**Problem**", text)
        self.assertIn("**Possible cause**", text)

    def test_long_fix_is_not_cut(self):
        text = rp.Report(title="T", problem="P", fix="line = yes\n" * 400, short=True).parts()[0]
        self.assertNotIn("line = yes", text)
        self.assertIn(f"**Suggested fix** (untested): see `{rp.DETAILS}`", text)


    def test_short_fix_survives_a_long_cause(self):
        text = rp.Report(title="T", problem=LONG, cause=LONG, fix="a = b", short=True).parts()[0]
        self.assertIn("a = b", text)

    def test_summary_is_never_cut(self):
        summary = "What we found. " * 60 + "Is this intended?"
        text = rp.Report(title="T", problem=LONG, cause=LONG, summary=summary, fix="x = y\n" * 400, short=True).parts()[0]
        self.assertIn(summary, text)
        self.assertLess(text.index(summary), text.index("**Problem**"))
        huge = rp.Report(title="T", problem=LONG, summary="Many words here. " * 200, short=True)
        self.assertFalse(huge.is_short())                 # passt nicht in eine Nachricht: teilen statt abschneiden
        self.assertTrue(all(rp.msg_len(p) <= rp.DISCORD_LIMIT for p in huge.parts()))


class Package(unittest.TestCase):
    def test_second_package_has_no_removed_files(self):
        with tempfile.TemporaryDirectory() as d:
            save = Path(d) / "a.sav"
            savegame(save)
            r = rp.Report(title="T", problem="P", saves=[save])
            first = rp.make_package(r, Path(d) / "out")
            r.saves = []
            second = rp.make_package(r, Path(d) / "out")
            self.assertEqual([p.name for p in rp.attachments(first)], ["a.sav"])
            self.assertEqual(rp.attachments(second), [])

    def test_details_and_attachments(self):
        with tempfile.TemporaryDirectory() as d:
            save, shot = Path(d) / "a.sav", Path(d) / "z.png"
            savegame(save)
            shot.write_bytes(b"p")
            r = rp.Report(title="T", problem=LONG, fix="x = y", saves=[save], screenshots=[shot], short=True)
            folder = rp.make_package(r, Path(d) / "out")
            self.assertEqual([p.name for p in rp.attachments(folder)], [rp.DETAILS, "picture_1.png", "a.sav"])
            self.assertIn(LONG.strip(), (folder / rp.DETAILS).read_text(encoding="utf-8"))

    def test_saves_only_without_the_names_of_the_players(self):
        with tempfile.TemporaryDirectory() as d:
            good, odd, linked = savegame(Path(d) / "a.sav"), savegame(Path(d) / "b.sav", REST), savegame(Path(d) / "c.sav")
            before, left = [p.read_bytes() for p in (good, odd)], []
            folder = rp.make_package(rp.Report(title="T", problem="P", saves=[good, odd, linked], save_links={linked: "x"}), Path(d) / "out", cases.clean_file, left)
            self.assertEqual(([p.name for p in rp.attachments(folder)], left), (["a.sav"], [odd]))      # lieber keiner als einer mit Namen
            with zipfile.ZipFile(folder / "a.sav") as z:
                self.assertEqual(z.read("gamestate").decode("utf-8"), PLAYERS.replace('Käpt\\"n Kirk', "Player 1").replace("Spock", "Player 2") + REST)
            self.assertEqual([p.read_bytes() for p in (good, odd)], before)

    def test_no_details_without_shortening(self):
        with tempfile.TemporaryDirectory() as d:
            folder = rp.make_package(rp.Report(title="T", problem=LONG), Path(d))
            self.assertEqual(rp.attachments(folder), [])


class WindowsHelpers(unittest.TestCase):
    def test_hotkey_names(self):
        self.assertEqual(winhelp.parse_hotkey("F8"), (0, 0x77))
        self.assertEqual(winhelp.parse_hotkey("Strg+Alt+N"), (3, ord("N")))
        self.assertEqual(winhelp.parse_hotkey("ctrl + shift + F5"), (6, 0x74))
        for bad in ("", "N", "Shift+N", "F12", "F0", "Foo+F8", "Strg+", "Strg+ü"):
            self.assertIsNone(winhelp.parse_hotkey(bad), bad)

    def test_dropfiles_layout(self):
        data = winhelp.dropfiles([Path("a.png"), Path("ü.sav")])
        offset, *_, wide = struct.unpack("<IiiII", data[:20])
        self.assertEqual((offset, wide), (20, 1))
        self.assertEqual(data[20:].decode("utf-16-le"), "a.png\0ü.sav\0\0")

    def test_discord_uri(self):
        for link in ("https://discord.com/channels/1/2", "https://ptb.discord.com/channels/1/2/"):
            self.assertEqual(winhelp.discord_uri(link), "discord://-/channels/1/2")

    def test_nothing_to_copy(self):
        self.assertFalse(winhelp.copy_files([Path("gibt_es_nicht.xyz")]))


if __name__ == "__main__":
    unittest.main()
