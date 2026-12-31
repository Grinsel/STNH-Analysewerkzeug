"""Tests für die Farbdesigns: Ist alles lesbar? Start: python -m unittest discover tests"""
import ast
import re
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gui  # noqa: E402
import look  # noqa: E402
import tips  # noqa: E402


def light(colour: str) -> float:
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in parts)
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((light(a), light(b)), reverse=True)
    return (hi + .05) / (lo + .05)


class Themes(unittest.TestCase):
    def test_hints_stand_out(self):
        for name in look.THEMES:
            for safe in (False, True):
                with mock.patch.object(look.glance, "safe", safe):
                    p = look.palette(name)
                back, ink, size = tips.dress(p, {})
                self.assertGreaterEqual(contrast(back, ink), 7, name)
                self.assertGreaterEqual(contrast(back, p["bg"]), 7, name)        # hebt sich auch vom Fenster ab
                self.assertEqual(size, 10)
                back, ink, _ = tips.dress(p, {tips.STYLE: "window"})
                self.assertGreaterEqual(contrast(back, ink), 7, name)
        self.assertEqual([tips.dress(p, {tips.SIZE: x})[2] for x in ("small", "large", "off", "Unsinn")], [9, 13, 0, 10])

    def test_all_text_is_readable(self):
        bad = []
        for name, p in look.THEMES.items():
            need = 7 if name == "contrast" else 4 if name in ("light", "black") else 4.5         # die beiden alten Designs bleiben, wie sie waren
            tints = [i[2 if name in look.DARK else 1] for i in gui.STATUS_INFO.values()]
            pairs = [("fg", p["fg"], [p[k] for k in ("bg", "field", "head", "button", "active", "hit")] + tints), ("selfg", p["selfg"], [p["sel"]])]
            pairs += [(k, p[k], [p["bg"], p["field"]]) for k in ("muted", "accent", "ok", "bad", "warn")]
            bad += [(name, k, b, round(contrast(c, b), 1)) for k, c, backs in pairs for b in backs if contrast(c, b) < need]
        self.assertEqual(bad, [])

    def test_the_coloured_buttons_are_readable(self):
        for safe in (False, True):
            with mock.patch.object(look.glance, "safe", safe):
                for back in look.stop():
                    self.assertGreaterEqual(contrast(look.STOP_INK, back), 7, (safe, back))
        for back in (look.CALL, look.CALL_LIT):
            self.assertGreaterEqual(contrast(look.CALL_INK, back), 7)

    def test_every_button_that_ends_or_deletes_is_wine_red(self):
        """Auch ein neuer: „Abbrechen“, „Anhalten“, „Verwerfen“, „Löschen“. „Schließen“ bleibt neutral."""
        word, wrong = re.compile(r"(?:⏹|🗑)?\s*(?:Abbrechen|Anhalten|Verwerfen|Löschen|Nach dies\w+ \w+ anhalten)\b|🗑$"), []
        for f in sorted(Path(look.__file__).parent.glob("*.py")):
            for call in (n for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "Button"):
                got = {k.arg: k.value.value for k in call.keywords if isinstance(k.value, ast.Constant)}
                if isinstance(text := got.get("text"), str) and (word.match(text) is not None or text == "Schließen") and (text != "Schließen") != (got.get("style") in look.STOPS):
                    wrong.append((f.name, call.lineno, text))
        self.assertEqual(wrong, [])

    def test_themes_are_complete(self):
        self.assertEqual(set(look.THEMES), set(look.THEME_NAMES))
        self.assertEqual({frozenset(p) for p in look.THEMES.values()}, {frozenset(look.THEMES["black"])})

    def test_old_setting_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(gui, "CONFIG_FILE", Path(tmp) / "e.json"), \
                mock.patch.object(gui.locate, "settings", lambda cfg: {}):
            for saved, want in (({"dark": True}, "black"), ({"dark": False}, "light"), ({"theme": "blue"}, "blue"), ({"theme": "x"}, "black")):
                gui.CONFIG_FILE.write_text(json.dumps(saved), encoding="utf-8")
                self.assertEqual(gui.load_config()["theme"], want)


if __name__ == "__main__":
    unittest.main()
