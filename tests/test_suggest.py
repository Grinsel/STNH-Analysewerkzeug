"""Tests für Vorschläge. Start: python -m unittest discover tests"""
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

import report as rp  # noqa: E402
import savediff  # noqa: E402
import stepkeys  # noqa: E402
import suggest as sg  # noqa: E402
from appcase import AppCase  # noqa: E402


class Suggestions(unittest.TestCase):
    def make(self, *points, **kw):
        return sg.Suggestion(**({"title": "Upkeep", "mod_version": "287b59", "edition": "public", "game_version": "v4.6.2"} | kw), points=list(points))

    def test_one_post_from_several_points(self):
        a, b, off = sg.Point("Upkeep is 10.", "Make it 5.", "Too expensive."), sg.Point(idea="More slots."), sg.Point(idea="Done already.", use=False)
        text = self.make(a, b, off, sg.Point()).text()
        self.assertTrue(text.startswith("**Upkeep**\n**Mod Version:** 287b59\n**Mod Edition:** Public (Steam Workshop)\n**Game Version:** v4.6.2"))
        self.assertIn("__**1.**__\n**Now:** Upkeep is 10.\n**Suggestion:** Make it 5.\n**Why:** Too expensive.", text)
        self.assertIn("__**2.**__\n**Suggestion:** More slots.", text)
        self.assertNotIn("Done already", text)
        self.assertNotIn("1.", self.make(a).text().split("v4.6.2")[1])                  # ein Punkt braucht keine Nummer
        self.assertTrue(all(rp.msg_len(p) <= rp.DISCORD_LIMIT for p in rp.split_message(self.make(*[a] * 80).text())))

    def test_boxes_are_closed_in_every_message(self):
        a = sg.Point("Upkeep is `10`.", "Make it 5.", "- **bold** list")
        text = self.make(a).text(True)
        self.assertIn("**Now**\n```\nUpkeep is 10.\n```\n**Suggestion**\n```\nMake it 5.\n```\n**Why**\n- **bold** list", text)
        long = self.make(sg.Point("One sentence about upkeep. " * 200, "Another line.\n" * 200, "Because. " * 300))
        parts = rp.split_message(long.text(True))
        self.assertGreater(len(parts), 3)
        for p in parts:
            self.assertEqual(p.count("```") % 2, 0)
            self.assertLessEqual(rp.msg_len(p), rp.DISCORD_LIMIT)
        self.assertIn("Noch deutsch", self.make(sg.Point(idea="Der Unterhalt ist zu hoch und nicht gut")).hints()[0])       # auch im Kasten geprüft

    def test_private_paths_are_hidden(self):
        self.assertNotIn("Muster", self.make(sg.Point(now="C:\\Users\\Muster\\x.txt")).text())

    def test_hints(self):
        self.assertEqual(self.make(sg.Point(idea="Make it 5.")).hints(), [])
        self.assertEqual(self.make(sg.Point(now="It is 10."), title="").hints(), ["Titel fehlt", "Noch kein Vorschlag im Beitrag"])
        self.assertIn("Noch deutsch", self.make(sg.Point(idea="Der Unterhalt ist zu hoch und nicht gut")).hints()[0])

    def test_saved_and_listed_with_edition(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "2026-12-24_100000v.json"
            sg.write(f, self.make(sg.Point("a", "b", "c", False), link="x"))
            self.assertEqual(sg.read(f), self.make(sg.Point("a", "b", "c", False), link="x"))
            (Path(tmp) / "kaputt.json").write_text("{", encoding="utf-8")
            c, = sg.listed(Path(tmp))
            self.assertEqual((c.title, c.edition, c.kind, c.day, c.archived), ("Upkeep", "public", "suggestion", "24.12.2026", False))
            moved, = sg.move([f], True)
            self.assertTrue(sg.listed(Path(tmp))[0].archived)
            self.assertEqual(sg.move([moved], False), [f])

    def test_channels_are_not_mixed_up(self):
        self.assertEqual({k: v[0] for k, v in sg.CHANNELS.items()}, {"beta": "stnh_beta_suggestions", "public": "stnh_suggestions"})
        self.assertTrue(sg.CHANNELS["beta"][1].endswith("/1094567094059814912") and sg.CHANNELS["public"][1].endswith("/322387354591428608"))

    def test_income_lines(self):
        st = savediff.State(Path("x"), date="2250.03.01", budget={"energy": (300.0, 180.5, 0.0), "food": (10.0, 0.0, -4.0), "zero": (0.0, 0.0, 0.0)})
        self.assertEqual(sg.income_lines(st), [
            ("energy", "energy: +119.5 per month (income 300, expenses 180.5; year 2250)"),
            ("food", "food: +6 per month (income 10, expenses 0, trade -4; year 2250)")])

    def test_names_as_the_empire_sees_them(self):
        texts = {"sr_crew": "Trained Officers", "sr_crew_psionic_consensus": "§YBio-Forms§!", "energy": "Energy", "sr_x": "£x£ $sr_crew$ X"}
        index = types.SimpleNamespace(entries={"english": {k: types.SimpleNamespace(text=v) for k, v in texts.items()}})
        st = savediff.State(Path("x"), date="2250.03.01", budget={k: (3.0, 1.0, 0.0) for k in ("sr_crew", "energy", "sr_x", "sr_new")})
        self.assertEqual(sg.resource_names(st, index), {"sr_crew": "Trained Officers", "energy": "Energy", "sr_x": "Trained Officers X"})
        st.values["Regierung"] = {"authority": "auth_psionic_consensus"}
        names = sg.resource_names(st, index)
        self.assertEqual(names["sr_crew"], "Bio-Forms")
        self.assertEqual([line.split(":")[0] for _, line in sg.income_lines(st, names)],
                         ["Bio-Forms (sr_crew)", "Energy", "Trained Officers X (sr_x)", "sr_new"])


class Reopened(AppCase):
    def test_nothing_is_lost_when_a_suggestion_is_opened_again(self):
        f = self.app.SUGGESTIONS / "2026-12-24_100000v.json"
        points = [sg.Point("a", "b", "c", False), sg.Point("d")]
        sg.write(f, sg.Suggestion(title="T", points=list(points)))
        for _ in range(2):
            self.app.open_suggestion(f)
            self.app.update()
            win = self.app._suggestion
            self.assertEqual([t.get("1.0", "end").strip() for t in win.txt.values()], ["a", "b", "c"])
            win.go(1)
            win.go(0)
            win.close()
            self.assertEqual(sg.read(f).points, points)


class InTheWindow(AppCase):
    def setUp(self):
        super().setUp()
        self.app.new_suggestion()
        self.win = self.app._suggestion
        self.copied = []
        for target, name, value in ((self.app, "copy_str", self.copied.append), (stepkeys.winhelp.Hotkey, "start", lambda s: True), (stepkeys.winhelp.Hotkey, "stop", lambda s: None)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.win.vars["title"].set("Upkeep")
        self.win.txt["idea"].insert("1.0", "Make it 5.")
        self.app.update()

    def test_title_then_post_with_the_key(self):
        w = self.win
        w.var_hotkey.set(True)
        w._toggle_hotkey()
        w.next_step()
        w.next_step()
        self.assertEqual(self.copied, ["Upkeep", w.s.text(True)])
        self.assertIn("```\nMake it 5.\n```", self.copied[1])
        w.next_step()
        self.assertEqual((len(self.copied), w.var_hotkey.get(), w._step, w._bubble), (2, False, 0, None))

    def test_boxes_can_be_switched_off(self):
        w = self.win
        w.var_boxed.set(False)
        w.app.set_option("suggest_boxed", False)
        w.show()
        self.assertNotIn("```", w.prev.get("1.0", "end"))
        w.close()
        self.app.new_suggestion()
        self.assertFalse(self.app._suggestion.var_boxed.get())

    def test_only_one_post_has_the_key(self):
        r, w = self.app.report_page, self.win
        for x in (r, w):
            x.var_hotkey.set(True)
            x._toggle_hotkey()
        self.assertEqual((r.var_hotkey.get(), w.var_hotkey.get(), self.app.key_owner), (False, True, w))
        w.close()
        self.assertIsNone(self.app.key_owner)

    def test_typing_starts_the_steps_again(self):
        w = self.win
        w.next_step()
        w.txt["idea"].insert("end", " Or 4.")
        w.changed()
        self.assertEqual(w._step, 0)


if __name__ == "__main__":
    unittest.main()
